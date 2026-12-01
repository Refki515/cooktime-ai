from threading import Event, Thread

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from app.services.registry import ModelRegistry


class DeterministicUnitModel:
    def predict(self, text):
        assert text.startswith("Bahan: ")
        return 0, [0.7, 0.2, 0.1], 1.25, False


def loader(model_id):
    if model_id == "indobert":
        raise ValueError("private path")
    return DeterministicUnitModel()


@pytest.fixture
def client():
    with TestClient(create_app(registry=ModelRegistry(loader))) as http:
        yield http


def json_recipe(**overrides):
    return {"ingredients": "Telur", "instructions": "Aduk 5 menit", "models": ["tfidf_lr"], **overrides}


def test_health_and_lazy_metadata(client):
    assert client.get("/api/v1/health").json()["status"] == "ok"
    models = client.get("/api/v1/models").json()["models"]
    assert {row["status"] for row in models} == {"not_loaded"}


@pytest.mark.parametrize(("overrides", "code"), [
    ({"ingredients": ""}, "INVALID_INPUT"),
    ({"instructions": " \u200b \n "}, "INVALID_INPUT"),
    ({"models": ["invalid"]}, "INVALID_MODEL"),
    ({"models": ["tfidf_lr", "tfidf_lr"]}, "INVALID_MODEL"),
    ({"ingredients": "a" * 12001}, "INPUT_TOO_LONG"),
])
def test_validation(client, overrides, code):
    reply = client.post("/api/v1/predict", json=json_recipe(**overrides))
    assert reply.status_code == 422
    assert reply.json()["error"]["code"] == code


def test_malformed_and_body_size(client):
    endpoint = "/api/v1/predict"
    assert client.post(endpoint, content="{", headers={"content-type":"application/json"}).status_code == 400
    assert client.post(endpoint, content=b" " * (512 * 1024 + 1), headers={"content-type":"application/json"}).status_code == 413


def test_partial_identifies_failure_and_reuses_model(client):
    reply = client.post("/api/v1/predict", json=json_recipe(models=["indobert", "tfidf_lr"]))
    assert reply.status_code == 200
    data = reply.json()
    assert data["status"] == "partial_success"
    failure, success = data["results"]
    assert failure["error_code"] == "MODEL_LOADING_FAILED" and "private path" not in reply.text
    assert failure.get("probabilities") is None
    assert sum(row["probability"] for row in success["probabilities"]) == pytest.approx(1)
    assert success["initialization_time_ms"] is not None
    second = client.post("/api/v1/predict", json=json_recipe()).json()["results"][0]
    assert second["initialization_time_ms"] is None


def test_total_loading_failure(client):
    reply = client.post("/api/v1/predict", json=json_recipe(models=["indobert"]))
    assert reply.status_code == 503
    assert reply.json()["error"]["code"] == "MODEL_LOADING_FAILED"


def test_total_inference_failure_is_safe():
    class BrokenModel:
        def predict(self, text):
            raise RuntimeError("private traceback")

    with TestClient(create_app(registry=ModelRegistry(lambda model_id: BrokenModel()))) as client:
        reply = client.post("/api/v1/predict", json=json_recipe())
        assert reply.status_code == 500
        assert reply.json()["error"]["code"] == "INFERENCE_FAILED"
        assert "private traceback" not in reply.text


def test_real_tfidf_survives_an_unavailable_model():
    settings = Settings(disabled=frozenset({"indobert"}))
    try:
        (settings.models / "checksums.json").read_bytes()
    except OSError:
        pytest.skip("Verified model bundle is unavailable")

    with TestClient(create_app(settings=settings)) as client:
        response = client.post("/api/v1/predict", json=json_recipe(models=["tfidf_lr", "indobert"]))
        assert response.status_code == 200
        assert response.json()["status"] == "partial_success"
        baseline, disabled = response.json()["results"]
        assert baseline["status"] == "success"
        assert disabled["error_code"] == "MODEL_NOT_AVAILABLE"


def test_cors_and_private_routes(client):
    permitted = client.options("/api/v1/predict", headers={
        "Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST",
    })
    assert permitted.headers["access-control-allow-origin"] == "http://localhost:5173"
    denied = client.options("/api/v1/predict", headers={
        "Origin": "https://outside.example", "Access-Control-Request-Method": "POST",
    })
    assert "access-control-allow-origin" not in denied.headers
    assert client.get("/artifacts/models/bilstm/model.pt").status_code == 404
    assert client.get("/raw/validation.csv").status_code == 404


def test_concurrent_admission_preserves_loading_state():
    entered, release = Event(), Event()

    def load_once(model_id):
        entered.set()
        assert release.wait(5)
        return DeterministicUnitModel()

    with TestClient(create_app(registry=ModelRegistry(load_once))) as client:
        replies = []
        worker = Thread(target=lambda: replies.append(client.post("/api/v1/predict", json=json_recipe())))
        worker.start()
        try:
            assert entered.wait(5)
            assert client.get("/api/v1/models").json()["models"][0]["status"] == "loading"
            assert client.post("/api/v1/predict", json=json_recipe()).status_code == 429
        finally:
            release.set()
            worker.join(5)
        assert replies[0].status_code == 200
