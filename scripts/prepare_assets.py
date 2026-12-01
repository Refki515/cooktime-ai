"""Verify research archives and prepare a private project-local copy."""

import argparse
import hashlib
import json
import re
import shutil
import stat
from pathlib import Path, PurePosixPath
from uuid import uuid4
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
MODEL_FILES = (
    "software_config.json", "environment_requirements.txt", "export_validation.csv",
    "tfidf/tfidf_lr.joblib", "bilstm/model.pt", "bilstm/config.json",
    "bilstm/vocabulary.json", "bilstm/architecture.py", "indobert/config.json",
    "indobert/model.safetensors", "indobert/tokenizer_config.json", "indobert/tokenizer.json",
)
DATASET_FILES = ("research_config.json", "split_manifest.csv", "validation.csv")
STAT_FILES = (
    "per_class_summary.csv", "confusion_matrix_analysis.csv", "temporal_subset_summary.csv",
    "temporal_differences.csv", "prediction_flip_summary.csv", "paired_group_bootstrap_results.csv",
    "ordinal_error_summary.csv", "computational_efficiency.csv", "tfidf_efficiency.csv",
)
RESEARCH_FILES = (
    "final_testing/locked_protocol.json", "final_testing/environment_info.json",
    "final_testing/final_test_summary.csv", "final_testing/final_metrics_per_seed.csv",
    "final_testing/baseline_test_results.csv", "advanced_experiments/ablation_comparison.csv",
    "robustness_validation/robustness_summary.csv", "robustness_validation/validation_predictions.csv",
    *(f"final_testing/statistical_analysis/{name}" for name in STAT_FILES),
)
SOURCES = {
    "models": ("CookTime_Software_Model_Bundle.zip", "checksums.json", MODEL_FILES),
    "dataset": ("CookTime_Dataset_v1.0.zip", "checksums.json", DATASET_FILES),
    "research": ("CookTime_Final_Research_Results.zip", "report_checksums.json", RESEARCH_FILES),
}
WINDOWS_RESERVED = re.compile(r"CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³]", re.I)
MAX_EXPANDED_BYTES = 1024 * 1024 * 1024


def verified_manifest(archive: ZipFile, manifest_name: str) -> dict[str, str]:
    seen = set()
    files = set()
    total_size = 0
    for member in archive.infolist():
        name = member.filename
        parts = name.rstrip("/").split("/")
        if (
            "\\" in name or PurePosixPath(name).is_absolute()
            or any(
                not part or part in (".", "..") or part.endswith((".", " "))
                or re.search(r'[:*?"<>|\x00-\x1f]', part)
                or WINDOWS_RESERVED.fullmatch(part.split(".")[0])
                for part in parts
            )
            or stat.S_ISLNK(member.external_attr >> 16)
        ):
            raise ValueError("Unsafe archive member.")
        key = name.rstrip("/").casefold()
        if key in seen:
            raise ValueError("Archive contains an ambiguous member.")
        seen.add(key)
        if not member.is_dir():
            files.add(name)
        total_size += member.file_size
        if total_size > MAX_EXPANDED_BYTES:
            raise ValueError("Archive exceeds the expanded size limit.")

    manifest = json.loads(archive.read(manifest_name))
    if not isinstance(manifest, dict) or set(manifest) != files - {manifest_name}:
        raise ValueError("Archive contents do not match the manifest.")
    for name, expected in manifest.items():
        with archive.open(name) as stream:
            observed = hashlib.file_digest(stream, "sha256").hexdigest()
        if observed != expected:
            raise ValueError(f"SHA-256 mismatch: {name}")
    return manifest


def staged_matches(target: Path, archive: ZipFile, manifest_name: str, names: tuple, hashes: dict) -> bool:
    if not target.is_dir() or target.is_symlink():
        return False
    try:
        if (target / manifest_name).read_bytes() != archive.read(manifest_name):
            return False
        for name in names:
            path = target / name
            if path.resolve() != target / name or not path.is_file():
                return False
            with path.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != hashes[name]:
                    return False
    except OSError:
        return False
    return True


def validate_model_config(staging: Path) -> None:
    def data(name):
        return json.loads((staging / name).read_text(encoding="utf-8"))

    software = data("software_config.json")
    bilstm = data("bilstm/config.json")
    vocabulary = data("bilstm/vocabulary.json")
    indobert = data("indobert/config.json")
    tokenizer = data("indobert/tokenizer.json")
    if software["training_scenario"] != "E3_combined" or software["deployment_seed"] != 42:
        raise ValueError("Unexpected deployment configuration.")
    if (
        len(vocabulary) != 2479 or vocabulary.get("<pad>") != 0 or vocabulary.get("<unk>") != 1
        or set(vocabulary.values()) != set(range(2479)) or bilstm["max_length"] != 351
    ):
        raise ValueError("Unexpected BiLSTM vocabulary/configuration.")
    if (
        indobert["id2label"] != {"0": "Fast", "1": "Medium", "2": "Slow"}
        or software["indobert_max_length"] != 384
        or tokenizer.get("model", {}).get("type") != "WordPiece"
    ):
        raise ValueError("Unexpected IndoBERT labels/tokenizer.")


def prepare(source: Path, target_root: Path, verify_only: bool = False) -> None:
    target_root = target_root.resolve()
    source = source.resolve()
    if source.is_relative_to(target_root) or target_root.is_relative_to(source):
        raise ValueError("The source and private destination must be separate.")
    for notebook in ("CookTime_Experimental_Design.ipynb", "Data Engineer Dataset.ipynb"):
        if not (source / notebook).is_file():
            raise FileNotFoundError(notebook)
    for section, (filename, manifest_name, names) in SOURCES.items():
        target = target_root / section
        with ZipFile(source / filename) as archive:
            hashes = verified_manifest(archive, manifest_name)
            if not set(names).issubset(hashes):
                raise ValueError(f"Required entries missing: {filename}")
            print(f"{filename}: {len(hashes)} SHA-256 hashes verified", flush=True)
            if verify_only or staged_matches(target, archive, manifest_name, names, hashes):
                continue
            if target.exists():
                raise ValueError(f"Existing private directory {section} differs. Use a clean destination.")
            target_root.mkdir(parents=True, exist_ok=True)
            staging = target_root / f".{section}-{uuid4().hex}"
            staging.mkdir()
            try:
                for name in (*names, manifest_name):
                    path = staging / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with archive.open(name) as stream, path.open("xb") as output:
                        shutil.copyfileobj(stream, output)
                if not staged_matches(staging, archive, manifest_name, names, hashes):
                    raise ValueError(f"Staged verification failed for {section}")
                if section == "models":
                    validate_model_config(staging)
                staging.rename(target)
            finally:
                if staging.is_dir():
                    shutil.rmtree(staging)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True, help="Folder containing five original assets")
    parser.add_argument("--target", type=Path, default=ROOT / "artifacts")
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    prepare(args.source, args.target, args.verify_only)


if __name__ == "__main__":
    main()
