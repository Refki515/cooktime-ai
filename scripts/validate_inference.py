"""Compare the verified CPU runtime with the 206-recipe E3 validation references."""

import argparse
import csv
import json
import os
import platform
import sys
from importlib.metadata import version
from pathlib import Path
from statistics import median
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
MODEL_NAMES = {"tfidf_lr": "TF-IDF + LR", "bilstm": "BiLSTM", "indobert": "IndoBERT"}
REFERENCE_FILE = "robustness_validation/validation_predictions.csv"
EXPECTED_ROWS = 206
PROBABILITY_TOLERANCE = 1e-5
RUNTIME_PACKAGES = (
    "torch", "transformers", "tokenizers", "safetensors", "scikit-learn", "numpy",
    "scipy", "joblib", "threadpoolctl",
)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def runtime_packages():
    return {package: version(package) for package in RUNTIME_PACKAGES}


def reference_labels(rows, model, recipe_ids):
    labels = {}
    for row in rows:
        if (row["Model"], row["Scenario"], row["seed"]) != (model, "E3_combined", "42"):
            continue
        recipe_id = row["id"]
        if recipe_id in labels:
            raise ValueError("Reference contains a duplicate recipe ID.")
        label = int(row["predicted"])
        if label not in range(3):
            raise ValueError("Reference contains an invalid class ID.")
        labels[recipe_id] = label
    if labels.keys() != recipe_ids:
        raise ValueError("Reference recipe IDs do not match the verified validation split.")
    return labels


def windows_peak_working_set_mib():
    if sys.platform != "win32":
        return None
    from ctypes import Structure, byref, c_size_t, sizeof, windll
    from ctypes.wintypes import DWORD, HANDLE

    class ProcessMemoryCounters(Structure):
        _fields_ = [
            ("cb", DWORD),
            ("page_fault_count", DWORD),
            ("peak_working_set_size", c_size_t),
            ("working_set_size", c_size_t),
            ("peak_paged_pool", c_size_t),
            ("paged_pool", c_size_t),
            ("peak_nonpaged_pool", c_size_t),
            ("nonpaged_pool", c_size_t),
            ("pagefile_usage", c_size_t),
            ("peak_pagefile_usage", c_size_t),
        ]

    metrics = ProcessMemoryCounters()
    metrics.cb = sizeof(metrics)
    get_current_process = windll.kernel32.GetCurrentProcess
    get_current_process.restype = HANDLE
    if not windll.psapi.GetProcessMemoryInfo(
        HANDLE(get_current_process()), byref(metrics), DWORD(metrics.cb)
    ):
        return None
    return metrics.peak_working_set_size / 1024**2


def validate(artifact_root, model_ids, threads):
    start = perf_counter()
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    import torch

    from app.services.integrity import verify_entries
    from app.services.model_adapters import MODEL_MANIFEST_SHA256, load_model
    from app.services.preprocessing import build_text

    torch.set_num_threads(threads)
    dataset = artifact_root / "dataset"
    research = artifact_root / "research"
    verify_entries(dataset, ("validation.csv",))
    verify_entries(research, (REFERENCE_FILE,), "report_checksums.json")
    validation = read_csv(dataset / "validation.csv")
    recipes = {
        row["id"]: build_text(row["text_ingredient"], row["text_instruction"]) for row in validation
    }
    if len(validation) != EXPECTED_ROWS or len(recipes) != EXPECTED_ROWS or "" in recipes:
        raise ValueError("Validation must have exactly 206 non-empty, unique recipe IDs.")
    if any(recipes[row["id"]] != row["text_combined"] for row in validation):
        raise ValueError("Runtime preprocessing differs from the verified E3 text.")
    colab_rows = read_csv(research / REFERENCE_FILE)
    setup_ms = (perf_counter() - start) * 1000

    model_results = {}
    disagreements = {}
    for model_id in model_ids:
        start = perf_counter()
        adapter = load_model(model_id, artifact_root / "models")
        load_ms = (perf_counter() - start) * 1000
        predictions = {recipe_id: adapter.predict(text) for recipe_id, text in recipes.items()}
        durations = [prediction[2] for prediction in predictions.values()]
        warm_durations = sorted(durations[1:])
        probability_difference = None
        if model_id == "tfidf_lr":
            texts = list(recipes.values())
            labels = dict(zip(recipes, adapter.pipeline.predict(texts), strict=True))
            probabilities = adapter.pipeline.predict_proba(texts)
            probability_difference = max(
                abs(predictions[recipe_id][1][class_id] - float(row[column]))
                for recipe_id, row in zip(recipes, probabilities, strict=True)
                for class_id, column in enumerate(adapter.probability_columns)
            )
            reference = "Verified exported Joblib pipeline called directly in the same CPU runtime"
        else:
            labels = reference_labels(colab_rows, MODEL_NAMES[model_id], recipes.keys())
            reference = f"{REFERENCE_FILE} · E3_combined · seed 42"
        differing_ids = [
            recipe_id for recipe_id, predicted in predictions.items() if predicted[0] != labels[recipe_id]
        ]
        if differing_ids:
            disagreements[model_id] = differing_ids
        model_results[model_id] = {
            "reference": reference,
            "matches": len(recipes) - len(differing_ids),
            "mismatches": len(differing_ids),
            "valid_probability_distributions": len(predictions),
            "max_probability_difference_vs_reference": probability_difference,
            "probability_comparison_tolerance": (
                PROBABILITY_TOLERANCE if probability_difference is not None else None
            ),
            "truncated_inputs": (
                None if model_id == "tfidf_lr" else sum(result[3] for result in predictions.values())
            ),
            "load_ms": load_ms,
            "first_inference_ms": durations[0],
            "warm_inference_median_ms": median(warm_durations),
            "warm_inference_p95_ms": warm_durations[(95 * len(warm_durations) - 1) // 100],
        }
        print(
            f"{model_id}: {len(recipes) - len(differing_ids)}/{len(recipes)} labels match",
            flush=True,
        )
        del adapter

    evidence = {
        "device": "cpu",
        "system": platform.platform(),
        "python_version": platform.python_version(),
        "runtime_packages": runtime_packages(),
        "torch_intraop_threads": torch.get_num_threads(),
        "model_manifest_sha256": MODEL_MANIFEST_SHA256,
        "source": "CookTime_Dataset_v1.0.zip::validation.csv",
        "split": "validation",
        "scenario": "E3_combined",
        "sample_count": len(recipes),
        "preprocessing_matches": len(recipes),
        "offline_mode": True,
        "setup_ms": setup_ms,
        "process_peak_working_set_mib": windows_peak_working_set_mib(),
        "models": model_results,
        "reference_gaps": [
            "TF-IDF per-recipe Colab predictions are unavailable.",
            "Neural model per-class Colab probabilities are unavailable.",
        ],
    }
    return evidence, disagreements


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifacts", type=Path, default=ROOT / "artifacts")
    parser.add_argument("--model", action="append", choices=MODEL_NAMES)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--output", type=Path, default=ROOT / "outputs/evidence/model-validation.json")
    args = parser.parse_args()
    if args.threads < 1:
        parser.error("--threads must be a positive integer")
    sys.path.insert(0, str(ROOT / "backend"))
    evidence, disagreements = validate(args.artifacts, args.model or MODEL_NAMES, args.threads)
    if disagreements:
        write_json(args.artifacts / "validation-mismatches.private.json", disagreements)
    write_json(args.output, evidence)
    return 1 if disagreements or any(
        (model["max_probability_difference_vs_reference"] or 0) > PROBABILITY_TOLERANCE
        for model in evidence["models"].values()
    ) else 0


if __name__ == "__main__":
    raise SystemExit(main())
