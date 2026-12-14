import json
import logging

from django.conf import settings
from django.db import DatabaseError, connection

from ml.vision.pipeline import available

logger = logging.getLogger(__name__)


def mysql_status():
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except DatabaseError as error:
        logger.warning("MySQL readiness check failed (%s)", type(error).__name__)
        return "unavailable"
    return "available"


def qwen_file_status():
    path = settings.QWEN_MODEL_PATH
    if path is None:
        return "not_configured"
    if not path.is_file() or path.suffix.lower() != ".gguf":
        return "unavailable"
    try:
        with path.open("rb") as file:
            return "available" if file.read(4) == b"GGUF" else "unavailable"
    except OSError:
        return "unavailable"


def qwen_smoke_status(file_status):
    if file_status != "available":
        return file_status
    evidence = settings.QWEN_SMOKE_EVIDENCE
    if evidence is None:
        return "not_verified"
    try:
        with evidence.open("rb") as report:
            entry = json.loads(report.read(8192))
        model = settings.QWEN_MODEL_PATH.stat()
        identity = {
            "name": settings.QWEN_MODEL_PATH.name,
            "size": model.st_size,
            "modified_ns": model.st_mtime_ns,
        }
        if (isinstance(entry, dict) and entry.get("model_file") == identity
                and entry.get("output") == "I AM LEARNING PYTHON"):
            return "available"
    except (OSError, ValueError):
        pass
    return "not_verified"


def system_status():
    qwen_file = qwen_file_status()
    opencv = "available" if available() else "unavailable"
    from ml.vision.hand_landmarker import capabilities as hand_capabilities

    hand = hand_capabilities()
    enabled = bool(settings.HAND_TRACKING_ENABLED)
    if not enabled:
        hand_tracking = "not_configured"
    elif hand["runtime_verified"]:
        hand_tracking = "available"
    elif not hand["mediapipe_available"] or not hand["model_verified"]:
        hand_tracking = "unavailable"
    else:
        hand_tracking = "not_verified"
    return {
        "version": settings.VERSION,
        "phase": settings.PHASE,
        "execution": "local" if settings.DEBUG else "server",
        "backend": "available",
        "mysql": mysql_status(),
        "computer_vision": opencv,
        "opencv": opencv,
        "camera_processing": opencv if settings.LOCAL_PERSISTENCE_ENABLED else "not_configured",
        "mediapipe": "available" if hand["mediapipe_available"] else "unavailable",
        "hand_tracking": hand_tracking,
        "hand_tracking_model": "available" if hand["model_present"] else "unavailable",
        "hand_tracking_inference": (
            "available" if hand["inference_verified"] else "not_verified"
        ),
        "hand_tracking_landmark_schema": hand["landmark_schema_version"],
        "gesture": "not_implemented",
        "air_handwriting": "not_implemented",
        "cnn": "not_implemented", "bilstm": "not_implemented",
        "ocr": "not_implemented",
        "qwen_file": qwen_file,
        "qwen_inference": "not_verified" if qwen_file == "available" else qwen_file,
        "qwen_smoke": qwen_smoke_status(qwen_file),
        "online_ai": "not_configured",
    }
