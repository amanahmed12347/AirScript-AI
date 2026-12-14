"""Versioned MediaPipe hand landmark schema.

The topology follows MediaPipe's documented 21-point hand model.  Coordinates
are preserved as returned by the model: normalized image coordinates with the
origin at the top-left, x to the right and y downward.  Values are never
clamped here; rendering decides what falls inside the visible frame.
"""

from math import isfinite

SCHEMA_VERSION = 1
WRIST = 0
THUMB_TIP = 4
INDEX_TIP = 8
MIDDLE_TIP = 12
RING_TIP = 16
LITTLE_TIP = 20
FINGERTIPS = {
    "thumb": THUMB_TIP,
    "index": INDEX_TIP,
    "middle": MIDDLE_TIP,
    "ring": RING_TIP,
    "little": LITTLE_TIP,
}
LANDMARKS = (
    (0, "wrist"),
    (1, "thumb_cmc"),
    (2, "thumb_mcp"),
    (3, "thumb_ip"),
    (4, "thumb_tip"),
    (5, "index_mcp"),
    (6, "index_pip"),
    (7, "index_dip"),
    (8, "index_tip"),
    (9, "middle_mcp"),
    (10, "middle_pip"),
    (11, "middle_dip"),
    (12, "middle_tip"),
    (13, "ring_mcp"),
    (14, "ring_pip"),
    (15, "ring_dip"),
    (16, "ring_tip"),
    (17, "little_mcp"),
    (18, "little_pip"),
    (19, "little_dip"),
    (20, "little_tip"),
)
# Standard MediaPipe HAND_CONNECTIONS, used by the browser skeleton overlay.
CONNECTIONS = (
    (0, 1), (0, 5), (9, 13), (13, 17), (5, 9), (0, 17),
    (1, 2), (2, 3), (3, 4),
    (5, 6), (6, 7), (7, 8),
    (9, 10), (10, 11), (11, 12),
    (13, 14), (14, 15), (15, 16),
    (17, 18), (18, 19), (19, 20),
)
LANDMARK_COUNT = len(LANDMARKS)
CONNECTIONS_VALID = all(
    isinstance(a, int) and isinstance(b, int) and 0 <= a < b < LANDMARK_COUNT
    for a, b in CONNECTIONS
)


def finite(value):
    """Return a rounded finite float or ``None`` for unusable model output."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return round(number, 5) if isfinite(number) else None


def clean_landmark(landmark, index):
    return {
        "index": index,
        "x": finite(landmark.x),
        "y": finite(landmark.y),
        "z": finite(landmark.z),
    }


def clean_world_landmark(landmark, index):
    return {
        "index": index,
        "x": finite(landmark.x),
        "y": finite(landmark.y),
        "z": finite(landmark.z),
    }


def clean_handedness(categories):
    """MediaPipe returns one category list per hand; keep the best category."""
    if not categories:
        return None, None
    best = max(categories, key=lambda item: getattr(item, "score", 0.0))
    label = (getattr(best, "category_name", "") or "").upper()
    if label not in {"LEFT", "RIGHT"}:
        return None, None
    score = finite(getattr(best, "score", None))
    if score is None or not 0.0 <= score <= 1.0:
        return None, None
    return label, score


def extract_detections(result):
    """Convert a MediaPipe HandLandmarkerResult into plain dictionaries."""
    detections = []
    landmarks = getattr(result, "hand_landmarks", None) or []
    handedness = getattr(result, "handedness", None) or []
    world = getattr(result, "hand_world_landmarks", None) or []
    for index, points in enumerate(landmarks):
        if len(points) != LANDMARK_COUNT:
            continue
        label, score = clean_handedness(handedness[index] if index < len(handedness) else [])
        if label is None:
            # Ambiguous handedness is retained with a low score so it can be
            # matched by spatial continuity without being silently relabelled.
            label, score = "UNKNOWN", 0.0
        clean = [clean_landmark(point, position) for position, point in enumerate(points)]
        if any(item["x"] is None or item["y"] is None or item["z"] is None for item in clean):
            continue
        worlds = None
        if index < len(world) and len(world[index]) == LANDMARK_COUNT:
            worlds = [
                clean_world_landmark(point, position)
                for position, point in enumerate(world[index])
            ]
        detections.append(
            {
                "handedness": label,
                "handedness_score": score,
                "landmarks": clean,
                "world_landmarks": worlds,
            }
        )
    return detections


def index_tip(hand, smoothed=None):
    """Return the index fingertip description in normalized image space."""
    point = hand["landmarks"][INDEX_TIP]
    smoothed = smoothed or point
    return {
        "raw_x": point["x"],
        "raw_y": point["y"],
        "raw_z": point["z"],
        "smoothed_x": smoothed["x"],
        "smoothed_y": smoothed["y"],
        "in_frame": bool(
            0.0 <= point["x"] <= 1.0 and 0.0 <= point["y"] <= 1.0
        ),
    }


def serialize_hand(hand, smoothed=None):
    """Serialize one hand with every fingertip useful to later phases."""
    smoothed = smoothed or {}
    tips = {}
    for name, position in FINGERTIPS.items():
        point = hand["landmarks"][position]
        filtered = smoothed.get(position, point)
        tips[name] = {
            "raw_x": point["x"],
            "raw_y": point["y"],
            "raw_z": point["z"],
            "smoothed_x": filtered["x"],
            "smoothed_y": filtered["y"],
            "in_frame": bool(
                0.0 <= point["x"] <= 1.0 and 0.0 <= point["y"] <= 1.0
            ),
        }
    return {
        "tracking_id": hand["tracking_id"],
        "handedness": hand["handedness"],
        "handedness_score": hand["handedness_score"],
        "landmarks": hand["landmarks"],
        "world_landmarks": hand.get("world_landmarks"),
        "fingertips": tips,
        "index_tip": tips["index"],
        "thumb_tip": tips["thumb"],
    }
