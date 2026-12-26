"""Download and integrity check of the Face Landmarker model."""

import hashlib
import urllib.request
from pathlib import Path

MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/face_landmarker/"
    "face_landmarker/float16/1/face_landmarker.task"
)
MODEL_SHA256 = "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff"
MODEL_PATH = Path(__file__).resolve().parents[2] / "models" / "face_landmarker.task"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ensure_model(
    path: Path = MODEL_PATH, url: str = MODEL_URL, sha256: str = MODEL_SHA256
) -> Path:
    """Return the local model path, downloading it when missing or corrupt.

    Args:
        path: Where the model is stored.
        url: Where the model is downloaded from.
        sha256: Expected SHA-256 of the model file.

    Returns:
        Path to the verified model file.

    Raises:
        RuntimeError: If the model cannot be downloaded or its hash does not match.
    """
    if path.exists() and _sha256(path) == sha256:
        return path

    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(path.name + ".part")
    print(f"Downloading face model to {path} ...")
    try:
        urllib.request.urlretrieve(url, partial)
    except OSError as error:
        raise RuntimeError(f"Could not download the face model from {url}: {error}") from error

    if _sha256(partial) != sha256:
        partial.unlink()
        raise RuntimeError(f"Downloaded model does not match the expected SHA-256: {url}")

    partial.replace(path)
    return path
