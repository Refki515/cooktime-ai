import hashlib
import json
import math
import re
from pathlib import Path
from time import perf_counter
from types import ModuleType

from .integrity import verify_entries

LABELS = ("Fast", "Medium", "Slow")
LABEL_IDS = {label: index for index, label in enumerate(LABELS)}
# SHA-256 of CookTime_Software_Model_Bundle.zip::checksums.json for the original release.
MODEL_MANIFEST_SHA256 = "dbba82999b9d15f76d7cbc11776c9c499c074ea4b7357aed7cac02c888094a68"
MODEL_FILES = {
    "tfidf_lr": ("tfidf/tfidf_lr.joblib",),
    "bilstm": (
        "bilstm/model.pt",
        "bilstm/config.json",
        "bilstm/vocabulary.json",
        "bilstm/architecture.py",
    ),
    "indobert": (
        "indobert/config.json",
        "indobert/model.safetensors",
        "indobert/tokenizer_config.json",
        "indobert/tokenizer.json",
    ),
}


def _validate_probabilities(probabilities):
    if (
        len(probabilities) != 3
        or not all(math.isfinite(value) and 0 <= value <= 1 for value in probabilities)
        or abs(sum(probabilities) - 1) > 1e-5
    ):
        raise ValueError("Invalid probability distribution.")
    return probabilities


class TfidfAdapter:
    def __init__(self, pipeline):
        classes = list(pipeline.classes_)
        if sorted(classes) != [0, 1, 2]:
            raise ValueError("Unexpected TF-IDF pipeline classes.")
        self.pipeline = pipeline
        self.probability_columns = [classes.index(index) for index in range(3)]

    def predict(self, text):
        start = perf_counter()
        predicted = int(self.pipeline.predict([text])[0])
        raw_probabilities = self.pipeline.predict_proba([text])[0]
        elapsed_ms = (perf_counter() - start) * 1000
        if len(raw_probabilities) != 3 or predicted not in range(3):
            raise ValueError("Unexpected TF-IDF classification output.")
        probabilities = [float(raw_probabilities[column]) for column in self.probability_columns]
        return predicted, _validate_probabilities(probabilities), elapsed_ms, None


def encode_bilstm(text, vocabulary, pattern, max_length):
    tokens = pattern.findall(text)
    unknown = vocabulary["<unk>"]
    ids = [vocabulary.get(token.casefold(), unknown) for token in tokens[:max_length]]
    return ids or [unknown], len(tokens) > max_length


def neural_result(logits):
    import torch

    if tuple(logits.shape) != (1, 3):
        raise ValueError("Expected three logits for one recipe.")
    predicted = int(logits.argmax(dim=1).item())
    probabilities = torch.softmax(logits, dim=1)[0].tolist()
    return predicted, _validate_probabilities(probabilities)


class BiLstmAdapter:
    def __init__(self, model, vocabulary, pattern, max_length):
        self.model = model
        self.vocabulary = vocabulary
        self.pattern = pattern
        self.max_length = max_length

    def predict(self, text):
        import torch

        ids, truncated = encode_bilstm(text, self.vocabulary, self.pattern, self.max_length)
        input_ids = torch.tensor([ids], dtype=torch.long)
        lengths = torch.tensor([len(ids)], dtype=torch.long)
        with torch.inference_mode():
            start = perf_counter()
            logits = self.model(input_ids, lengths)
            elapsed_ms = (perf_counter() - start) * 1000
            predicted, probabilities = neural_result(logits)
        return predicted, probabilities, elapsed_ms, truncated


class IndoBertAdapter:
    def __init__(self, tokenizer, model, max_length):
        self.tokenizer = tokenizer
        self.model = model
        self.max_length = max_length

    def predict(self, text):
        import torch

        inputs = self.tokenizer(
            text,
            padding=True,
            truncation=True,
            max_length=self.max_length,
            pad_to_multiple_of=8,
            return_tensors="pt",
        )
        untruncated = self.tokenizer(
            text,
            truncation=False,
            verbose=False,
            return_attention_mask=False,
            return_token_type_ids=False,
        )
        with torch.inference_mode():
            start = perf_counter()
            logits = self.model(**inputs).logits
            elapsed_ms = (perf_counter() - start) * 1000
            predicted, probabilities = neural_result(logits)
        return predicted, probabilities, elapsed_ms, len(untruncated["input_ids"]) > self.max_length


def _read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _load_bilstm(directory, software):
    import torch

    config = _read_json(directory / "config.json")
    vocabulary = _read_json(directory / "vocabulary.json")
    model_config = config["model_config"]
    if (
        config["label_mapping"] != LABEL_IDS
        or config["max_length"] != 351
        or software["bilstm_max_length"] != 351
        or config["token_normalization"] != "casefold"
        or config["token_pattern"] != r"\[DURASI\]|\w+|[^\w\s]"
        or config["token_pattern_flags"] != int(re.IGNORECASE | re.UNICODE)
        or config["vocabulary_size"] != 2479
        or config["padding_index"] != 0
        or config["unknown_index"] != 1
        or len(vocabulary) != 2479
        or set(vocabulary.values()) != set(range(2479))
        or [vocabulary.get(token) for token in ("<pad>", "<unk>", "[durasi]")] != [0, 1, 2]
        or model_config["vocab_size"] != 2479
        or model_config["pad_idx"] != 0
        or model_config["num_classes"] != 3
    ):
        raise ValueError("Unexpected BiLSTM model configuration.")
    checkpoint = torch.load(directory / "model.pt", map_location="cpu", weights_only=True)
    if checkpoint["model_config"] != model_config or checkpoint["seed"] != software["deployment_seed"]:
        raise ValueError("Unexpected BiLSTM checkpoint metadata.")

    architecture_path = directory / "architecture.py"
    architecture = ModuleType("cooktime_exported_bilstm")
    # Load the verified source directly, skipping any adjacent bytecode cache.
    exec(compile(architecture_path.read_bytes(), str(architecture_path), "exec"), vars(architecture))
    model = architecture.TunableBiLSTM(**model_config)
    model.load_state_dict(checkpoint["model_state_dict"], strict=True)
    if sum(parameter.numel() for parameter in model.parameters()) != 417411:
        raise ValueError("Unexpected BiLSTM parameter count.")
    pattern = re.compile(config["token_pattern"], config["token_pattern_flags"])
    return BiLstmAdapter(model.eval(), vocabulary, pattern, config["max_length"])


def _load_indobert(directory, software):
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    max_length = software["indobert_max_length"]
    if max_length != 384:
        raise ValueError("Unexpected IndoBERT sequence limit.")
    tokenizer = AutoTokenizer.from_pretrained(directory, local_files_only=True)
    model, loading_info = AutoModelForSequenceClassification.from_pretrained(
        directory, local_files_only=True, output_loading_info=True, use_safetensors=True
    )
    if (
        any(loading_info.get(key) for key in ("missing_keys", "mismatched_keys", "error_msgs"))
        or model.config.id2label != dict(enumerate(LABELS))
        or model.config.label2id != LABEL_IDS
        or model.config.num_labels != 3
        or tuple(model.classifier.weight.shape) != (3, 768)
        or tuple(model.classifier.bias.shape) != (3,)
        or sum(parameter.numel() for parameter in model.parameters()) != 124443651
    ):
        raise ValueError("Unexpected IndoBERT classifier/checkpoint metadata.")
    adapter = IndoBertAdapter(tokenizer, model.to(device="cpu").eval(), max_length)
    with torch.inference_mode():
        inputs = tokenizer("Bahan: telur Instruksi: Rebus.", return_tensors="pt")
        neural_result(model(**inputs).logits)
    return adapter


def load_model(model_id, model_dir):
    directory = Path(model_dir).resolve()
    manifest = (directory / "checksums.json").read_bytes()
    if hashlib.sha256(manifest).hexdigest() != MODEL_MANIFEST_SHA256:
        raise ValueError("Model manifest does not match the original CookTime bundle.")
    verify_entries(directory, ("software_config.json", *MODEL_FILES[model_id]))
    software = _read_json(directory / "software_config.json")
    if (
        software["training_scenario"] != "E3_combined"
        or software["deployment_seed"] != 42
        or tuple(software["classes"][str(index)]["name"] for index in range(3)) != LABELS
    ):
        raise ValueError("Unexpected CookTime deployment provenance.")
    if model_id == "tfidf_lr":
        import joblib

        return TfidfAdapter(joblib.load(directory / "tfidf" / "tfidf_lr.joblib"))
    if model_id == "bilstm":
        return _load_bilstm(directory / "bilstm", software)
    indobert = directory / "indobert"
    if {path.name for path in indobert.iterdir()} != {
        Path(entry).name for entry in MODEL_FILES[model_id]
    }:
        raise ValueError("IndoBERT directory contains an unexpected artifact.")
    return _load_indobert(indobert, software)
