from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

ModelId = Literal["tfidf_lr", "bilstm", "indobert"]
ClassName = Literal["Fast", "Medium", "Slow"]


class RecipeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    recipe_name: str | None = Field(default=None, max_length=120)
    ingredients: str = Field(max_length=12000)
    instructions: str = Field(max_length=24000)
    models: list[str] = Field(min_length=1, max_length=3, json_schema_extra={"uniqueItems": True})


class ClassProbability(BaseModel):
    class_id: Literal[0, 1, 2]
    class_name: ClassName
    probability: float = Field(ge=0, le=1)


class SuccessfulModelResult(BaseModel):
    model_id: ModelId
    display_name: str
    status: Literal["success"]
    predicted_class_id: Literal[0, 1, 2]
    predicted_class: ClassName
    duration_range: str
    probabilities: list[ClassProbability] = Field(min_length=3, max_length=3)
    inference_time_ms: float = Field(ge=0, allow_inf_nan=False)
    initialization_time_ms: float | None
    input_truncated: bool | None
    deployment_seed: int | None


class FailedModelResult(BaseModel):
    model_id: ModelId
    display_name: str
    status: Literal["failed"]
    error_code: str
    message: str


class WarningMessage(BaseModel):
    code: str
    message: str


class PredictionResponse(BaseModel):
    request_id: str
    recipe_name: str | None
    status: Literal["success", "partial_success"]
    results: list[Annotated[SuccessfulModelResult | FailedModelResult, Field(discriminator="status")]]
    warnings: list[WarningMessage]
    processing_time_ms: float = Field(ge=0, allow_inf_nan=False)


class ErrorDetail(BaseModel):
    field: str | None
    reason: str
    model_id: ModelId | None = None


class ErrorPayload(BaseModel):
    code: str
    message: str
    details: list[ErrorDetail]


class ErrorResponse(BaseModel):
    error: ErrorPayload
