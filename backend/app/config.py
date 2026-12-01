import os
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODEL_IDS = ("tfidf_lr", "bilstm", "indobert")


def project_path(key, default):
    return (ROOT / Path(os.getenv(key, default))).resolve()


@dataclass(frozen=True)
class Settings:
    models: Path = field(default_factory=lambda: project_path("MODEL_DIR", "artifacts/models"))
    dataset: Path = field(default_factory=lambda: project_path("DATASET_DIR", "artifacts/dataset"))
    research: Path = field(default_factory=lambda: project_path("RESEARCH_DIR", "artifacts/research"))
    origins: tuple[str, ...] = field(default_factory=lambda: tuple(
        item.strip() for item in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
        if item.strip()
    ))
    disabled: frozenset[str] = field(default_factory=lambda: frozenset(
        item.strip() for item in os.getenv("COOKTIME_DISABLED_MODELS", "").split(",") if item.strip()
    ))
    body_limit: int = 512 * 1024

    def __post_init__(self):
        if any("*" in origin or not origin.startswith(("http://", "https://")) for origin in self.origins):
            raise ValueError("Explicit CORS origins are required.")
        if self.disabled - set(MODEL_IDS):
            raise ValueError("Unknown disabled model.")
        if os.getenv("MODEL_DEVICE", "cpu") != "cpu":
            raise ValueError("This deployment requires the CPU device.")
