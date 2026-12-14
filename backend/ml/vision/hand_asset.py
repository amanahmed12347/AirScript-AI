"""Pinned official MediaPipe hand landmark model metadata and validation."""

import os
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

MODEL_NAME = "MediaPipe Hand Landmarker (float16)"
MODEL_VERSION = "1"
MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/1/hand_landmarker.task"
)
MODEL_LICENSE = "Apache-2.0"
MODEL_SHA256 = "fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1"
MODEL_SIZE = 7_819_105
PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_MODEL_PATH = PROJECT_ROOT / "model_weights/mediapipe/hand_landmarker.task"
MODEL_PATH = DEFAULT_MODEL_PATH


def model_path():
    """Resolve the configured model path without importing Django eagerly."""
    configured = os.environ.get("MEDIAPIPE_MODEL_PATH", "").strip()
    if configured:
        path = Path(configured)
        return path if path.is_absolute() else PROJECT_ROOT / path
    try:
        from django.conf import settings

        path = getattr(settings, "MEDIAPIPE_MODEL_PATH", None)
        if path:
            return Path(path)
    except Exception:  # pragma: no cover - settings are available in the app
        pass
    return DEFAULT_MODEL_PATH


def _read(path):
    with path.open("rb") as file:
        return file.read(MODEL_SIZE + 1)


def metadata(path=None):
    """Return non-secret model metadata; never raises for missing files."""
    path = Path(path or model_path())
    try:
        stat = path.stat()
    except OSError:
        return {
            "name": MODEL_NAME,
            "version": MODEL_VERSION,
            "source": MODEL_URL,
            "license": MODEL_LICENSE,
            "sha256": MODEL_SHA256,
            "size": MODEL_SIZE,
            "present": False,
            "verified": False,
        }
    return {
        "name": MODEL_NAME,
        "version": MODEL_VERSION,
        "source": MODEL_URL,
        "license": MODEL_LICENSE,
        "sha256": MODEL_SHA256,
        "size": stat.st_size,
        "present": True,
        "verified": stat.st_size == MODEL_SIZE and _cached_verified(path, stat.st_size, stat.st_mtime_ns, stat.st_ino),
    }


@lru_cache(maxsize=4)
def _cached_verified(path, size, modified, inode):
    try:
        return sha256(_read(path)).hexdigest() == MODEL_SHA256
    except OSError:
        return False


def verified_model(path=None):
    """Return verified model bytes or raise ValueError with a stable code."""
    path = Path(path or model_path())
    try:
        data = _read(path)
    except OSError as error:
        raise ValueError("model_missing") from error
    if len(data) != MODEL_SIZE or sha256(data).hexdigest() != MODEL_SHA256:
        raise ValueError("model_invalid")
    return data
