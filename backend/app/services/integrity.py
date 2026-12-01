import hashlib
import json
from collections.abc import Iterable
from pathlib import Path


def read_manifest(path: Path) -> dict[str, str]:
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or not manifest:
        raise ValueError("Asset checksum manifest is invalid.")
    return manifest


def verify_entries(root: Path, names: Iterable[str], manifest_name: str = "checksums.json") -> None:
    base = root.resolve()
    manifest = read_manifest(base / manifest_name)
    for name in names:
        candidate = (base / name).resolve()
        if not candidate.is_relative_to(base) or not candidate.is_file():
            raise FileNotFoundError(name)
        with candidate.open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != manifest.get(name):
            raise ValueError(f"SHA-256 mismatch: {name}")
