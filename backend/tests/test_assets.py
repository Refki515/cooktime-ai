import hashlib
import json
from io import BytesIO
from zipfile import ZipFile

import pytest

from scripts.prepare_assets import verified_manifest


def archive_with(name, manifest_value):
    stream = BytesIO()
    with ZipFile(stream, "w") as archive:
        archive.writestr(name, b"verified")
        archive.writestr("checksums.json", json.dumps({name: manifest_value}))
    stream.seek(0)
    return ZipFile(stream)


def test_valid_archive():
    digest = hashlib.sha256(b"verified").hexdigest()
    with archive_with("folder/artifact.json", digest) as archive:
        assert verified_manifest(archive, "checksums.json") == {"folder/artifact.json": digest}


@pytest.mark.parametrize("member", ["../outside.txt", "C:/not-local.txt", "file.txt:stream", "aux.json"])
def test_rejects_unsafe_archive_members(member):
    with archive_with(member, "test") as archive, pytest.raises(ValueError, match="Unsafe archive member"):
        verified_manifest(archive, "checksums.json")


def test_detects_archive_hash_mismatch():
    with archive_with("safe.json", "not-the-hash") as archive, pytest.raises(ValueError, match="SHA-256 mismatch"):
        verified_manifest(archive, "checksums.json")
