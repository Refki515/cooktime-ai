import logging
import math
from dataclasses import dataclass, field
from threading import Lock
from time import perf_counter

logger = logging.getLogger(__name__)
CLASSES = ("Fast", "Medium", "Slow")
DURATIONS = ("≤30 menit", ">30 hingga 60 menit", ">60 menit")
MODEL_META = {
    "tfidf_lr": ("TF-IDF + LR", "TF-IDF dan Logistic Regression", None, None, None),
    "bilstm": ("BiLSTM", "Bidirectional LSTM dengan mean-max pooling", 42, 417411, 351),
    "indobert": ("IndoBERT", "BERT sequence classification", 42, 124443651, 384),
}
MESSAGES = {
    "MODEL_NOT_AVAILABLE": "Model tidak tersedia.",
    "MODEL_LOADING_FAILED": "Model belum dapat dimuat.",
    "INFERENCE_FAILED": "Model belum dapat menganalisis resep ini.",
}


@dataclass
class Slot:
    lock: Lock = field(default_factory=Lock)
    status: str = "not_loaded"
    model: object | None = None
    error_code: str | None = None


class ModelRegistry:
    def __init__(self, loader, disabled=()):
        self._loader = loader
        self._disabled = frozenset(disabled)
        self._slots = {key: Slot() for key in MODEL_META}
        self._admission = Lock()

    def metadata(self):
        rows = []
        for model_id, (name, architecture, seed, parameters, length) in MODEL_META.items():
            slot = self._slots[model_id]
            rows.append({
                "model_id": model_id, "display_name": name, "architecture": architecture,
                "deployment_seed": seed, "parameters": parameters, "max_sequence_length": length,
                "device": "cpu", "status": slot.status, "enabled": model_id not in self._disabled,
                "error_code": slot.error_code if slot.status == "failed" else None,
            })
        return rows

    def _get_or_load(self, model_id):
        if model_id in self._disabled:
            return None, None, "MODEL_NOT_AVAILABLE"
        slot = self._slots[model_id]
        with slot.lock:
            if slot.model is not None or slot.error_code is not None:
                return slot.model, None, slot.error_code
            slot.status = "loading"
            start = perf_counter()
            try:
                model = self._loader(model_id)
                if not callable(getattr(model, "predict", None)):
                    raise TypeError("Invalid adapter")
            except Exception as exc:
                slot.error_code = "MODEL_NOT_AVAILABLE" if isinstance(exc, FileNotFoundError) else "MODEL_LOADING_FAILED"
                slot.status = "failed"
                logger.warning("Model %s load failed (%s)", model_id, type(exc).__name__)
                return None, None, slot.error_code
            slot.model = model
            slot.status = "ready"
            return model, (perf_counter() - start) * 1000, None

    def infer(self, model_ids, text):
        if not self._admission.acquire(blocking=False):
            return None
        try:
            return [self._run(model_id, text) for model_id in model_ids]
        finally:
            self._admission.release()

    @staticmethod
    def _failure(result, code):
        return {**result, "status": "failed", "error_code": code, "message": MESSAGES[code]}

    def _run(self, model_id, text):
        name, _, seed, _, _ = MODEL_META[model_id]
        identity = {"model_id": model_id, "display_name": name}
        model, initialization, error = self._get_or_load(model_id)
        if error is not None:
            return self._failure(identity, error)
        try:
            category, probabilities, duration, truncated = model.predict(text)
            if (
                category not in range(3) or len(probabilities) != 3
                or not all(math.isfinite(x) and 0 <= x <= 1 for x in probabilities)
                or abs(sum(probabilities) - 1) > 1e-5
                or not math.isfinite(duration) or duration < 0
            ):
                raise ValueError("Invalid model result")
        except Exception as exc:
            logger.warning("Model %s inference failed (%s)", model_id, type(exc).__name__)
            return self._failure(identity, "INFERENCE_FAILED")
        return {
            **identity, "status": "success", "predicted_class_id": category,
            "predicted_class": CLASSES[category], "duration_range": DURATIONS[category],
            "probabilities": [
                {"class_id": index, "class_name": CLASSES[index], "probability": value}
                for index, value in enumerate(probabilities)
            ],
            "inference_time_ms": duration, "initialization_time_ms": initialization,
            "input_truncated": truncated, "deployment_seed": seed,
        }


def real_registry(settings):
    def loader(model_id):
        from .model_adapters import load_model

        return load_model(model_id, settings.models)

    return ModelRegistry(loader, settings.disabled)
