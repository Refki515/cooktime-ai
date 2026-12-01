import json
import logging
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from starlette.exceptions import HTTPException

from .config import Settings
from .schemas import ErrorResponse, PredictionResponse, RecipeRequest
from .services.preprocessing import build_text, clean_text
from .services.registry import MODEL_META, ModelRegistry, real_registry

logger = logging.getLogger(__name__)
SECTIONS = (
    "overview", "performance", "per-class", "confusion-matrices", "ablation", "temporal",
    "prediction-flips", "bootstrap", "ordinal-errors", "efficiency", "methodology",
)


class ApiFailure(Exception):
    def __init__(self, status, code, message, details=()):
        self.status = status
        self.code = code
        self.message = message
        self.details = list(details)


async def request_body(request, limit):
    content_type = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
    if content_type != "application/json":
        raise ApiFailure(400, "INVALID_INPUT", "Kirim permintaan dalam format JSON.")
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > limit:
            raise ApiFailure(413, "INPUT_TOO_LONG", "Ukuran permintaan melebihi batas.")
        body.extend(chunk)
    try:
        return json.loads(body.decode("utf-8"))
    except (UnicodeError, ValueError, RecursionError):
        raise ApiFailure(400, "INVALID_INPUT", "Format JSON tidak valid.") from None


def validation_failure(errors):
    details = []
    is_long = False
    for error in errors:
        field = next((key for key in error["loc"] if key in RecipeRequest.model_fields), None)
        kind = error["type"]
        is_long = is_long or kind == "string_too_long"
        details.append({"field": field, "reason": kind})
    if is_long:
        return ApiFailure(422, "INPUT_TOO_LONG", "Panjang teks melebihi batas.", details)
    return ApiFailure(422, "INVALID_INPUT", "Periksa kembali isian permintaan.", details)


def create_app(settings: Settings | None = None, registry: ModelRegistry | None = None):
    settings = settings or Settings()
    current_registry = registry or real_registry(settings)
    app = FastAPI(title="CookTime AI", version="1.0")
    app.add_middleware(CORSMiddleware, allow_origins=list(settings.origins),
                       allow_methods=["GET", "POST"], allow_headers=["Content-Type"],
                       expose_headers=["X-Request-ID"])

    @app.middleware("http")
    async def attach_request_id(request, call_next):
        request.state.request_id = uuid4().hex
        response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.request_id
        return response

    @app.exception_handler(ApiFailure)
    async def expected_error(request, error):
        return JSONResponse(
            {"error": {"code": error.code, "message": error.message, "details": error.details}},
            status_code=error.status,
        )

    @app.exception_handler(RequestValidationError)
    async def framework_validation(request, error):
        return await expected_error(request, validation_failure(error.errors()))

    @app.exception_handler(HTTPException)
    async def routing_error(request, error):
        code = {404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED"}.get(error.status_code, "INVALID_INPUT")
        return await expected_error(request, ApiFailure(error.status_code, code, "Permintaan tidak dapat diproses."))

    @app.exception_handler(Exception)
    async def unexpected_error(request, error):
        request_id = getattr(request.state, "request_id", "unknown")
        logger.error("API request %s failed (%s)", request_id, type(error).__name__)
        response = await expected_error(request, ApiFailure(500, "INTERNAL_ERROR", "Terjadi kesalahan pada layanan."))
        response.headers["X-Request-ID"] = request_id
        return response

    @app.get("/api/v1/health")
    def health():
        return {"status": "ok", "service": "CookTime AI", "api_version": "v1", "device": "cpu"}

    @app.get("/api/v1/models")
    def models():
        return {"models": current_registry.metadata()}

    @app.post("/api/v1/predict", response_model=PredictionResponse,
              responses={code: {"model": ErrorResponse} for code in (400, 413, 422, 429, 500, 503)},
              openapi_extra={"requestBody": {"required": True, "content": {
                  "application/json": {"schema": RecipeRequest.model_json_schema()}
              }}})
    async def predict(request: Request):
        data = await request_body(request, settings.body_limit)
        try:
            recipe = RecipeRequest.model_validate(data)
        except ValidationError as exc:
            raise validation_failure(exc.errors()) from None
        started = perf_counter()

        if any(model_id not in MODEL_META for model_id in recipe.models) or len(set(recipe.models)) != len(recipe.models):
            raise ApiFailure(422, "INVALID_MODEL", "Pilih satu hingga tiga model berbeda yang tersedia.",
                             [{"field": "models", "reason": "invalid_or_duplicate"}])
        blanks = [{"field": field, "reason": "blank"} for field in ("ingredients", "instructions")
                  if not clean_text(getattr(recipe, field))]
        if blanks:
            raise ApiFailure(422, "INVALID_INPUT", "Bahan dan instruksi memasak wajib diisi.", blanks)

        text = build_text(recipe.ingredients, recipe.instructions)
        results = await run_in_threadpool(current_registry.infer, recipe.models, text)
        if results is None:
            raise ApiFailure(429, "RESOURCE_LIMIT", "Analisis lain masih berjalan. Coba lagi sebentar.")
        good = [row for row in results if row["status"] == "success"]
        if not good:
            failures = [{"field": None, "reason": row["error_code"], "model_id": row["model_id"]}
                        for row in results]
            codes = {row["error_code"] for row in results}
            if "INFERENCE_FAILED" in codes:
                raise ApiFailure(500, "INFERENCE_FAILED", "Analisis belum berhasil.", failures)
            code = "MODEL_LOADING_FAILED" if "MODEL_LOADING_FAILED" in codes else "MODEL_NOT_AVAILABLE"
            raise ApiFailure(503, code, "Model yang dipilih belum dapat digunakan.", failures)
        disagreement = len({row["predicted_class_id"] for row in good}) > 1
        warnings = ([{"code": "MODEL_DISAGREEMENT", "message": "Model memberikan kategori yang berbeda."}]
                    if disagreement else [])
        return {
            "request_id": request.state.request_id, "recipe_name": recipe.recipe_name,
            "status": "success" if len(good) == len(results) else "partial_success",
            "results": results, "warnings": warnings, "processing_time_ms": (perf_counter() - started) * 1000,
        }

    def research_route(section):
        def endpoint(request: Request):
            from .services.research import ResearchData, ResearchUnavailable

            if not hasattr(app.state, "research"):
                app.state.research = ResearchData(settings.dataset, settings.research)
            if set(request.query_params) - {"split", "scope"}:
                raise ApiFailure(422, "INVALID_INPUT", "Filter penelitian tidak dikenal.")
            try:
                return app.state.research.get(section, request.query_params.get("split"),
                                              request.query_params.get("scope"))
            except ValueError:
                raise ApiFailure(422, "INVALID_INPUT", "Filter penelitian tidak tersedia.") from None
            except ResearchUnavailable:
                raise ApiFailure(503, "RESEARCH_DATA_UNAVAILABLE", "Bagian data penelitian ini belum tersedia.") from None
        return endpoint

    for section in SECTIONS:
        app.add_api_route(f"/api/v1/research/{section}", research_route(section),
                          methods=["GET"], name=f"research_{section.replace('-', '_')}")
    return app


app = create_app()
