import hashlib

import pytest

from src.services.face_model import ensure_model

CONTENT = b"model bytes"
DIGEST = hashlib.sha256(CONTENT).hexdigest()


def test_downloads_and_verifies_the_model(tmp_path):
    source = tmp_path / "source.task"
    source.write_bytes(CONTENT)

    path = ensure_model(tmp_path / "models" / "face.task", source.as_uri(), DIGEST)

    assert path.read_bytes() == CONTENT


def test_rejects_a_model_with_another_hash(tmp_path):
    source = tmp_path / "source.task"
    source.write_bytes(b"tampered")
    target = tmp_path / "face.task"

    with pytest.raises(RuntimeError, match="SHA-256"):
        ensure_model(target, source.as_uri(), DIGEST)

    assert list(tmp_path.glob("face.task*")) == []


def test_keeps_a_verified_model_without_downloading(tmp_path):
    target = tmp_path / "face.task"
    target.write_bytes(CONTENT)

    assert ensure_model(target, "file:///does/not/exist", DIGEST) == target
