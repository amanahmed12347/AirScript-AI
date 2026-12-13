import json
import math
from pathlib import PureWindowsPath

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator

sha256_validator = RegexValidator(r"\A[a-f0-9]{64}\Z", "Use a lower-case SHA-256 digest.")


def basename(value):
    if (
        value in {".", ".."}
        or PureWindowsPath(value).name != value
        or any(ord(char) < 32 for char in value)
    ):
        raise ValidationError("Use a filename without a directory or control characters.")


def finite_number(value, minimum, maximum):
    return type(value) in (int, float) and minimum <= value <= maximum and math.isfinite(value)


def bounded_json(value, max_bytes):
    try:
        payload = json.dumps(value, allow_nan=False, ensure_ascii=False).encode()
    except (TypeError, ValueError, RecursionError, UnicodeError) as error:
        raise ValidationError("Use finite, serializable JSON.") from error
    if len(payload) > max_bytes:
        raise ValidationError("JSON exceeds the size limit.")


def bounded_object(value):
    if not isinstance(value, dict):
        raise ValidationError("Use a JSON object.")
    bounded_json(value, 16_384)
    pending = [value]
    while pending:
        item = pending.pop()
        if isinstance(item, dict):
            for key, child in item.items():
                if not isinstance(key, str):
                    raise ValidationError("JSON object keys must be strings.")
                normalized = key.lower().replace("-", "_")
                if any(
                    part in normalized for part in ("password", "secret", "api_key", "access_token")
                ):
                    raise ValidationError("Credential fields are not permitted.")
                pending.append(child)
        elif isinstance(item, list):
            pending.extend(item)


def trajectory(value):
    if not isinstance(value, list) or not 1 <= len(value) <= 2048:
        raise ValidationError("Provide 1 to 2,048 trajectory points.")
    bounded_json(value, 131_072)
    previous = -1
    for point in value:
        if (
            not isinstance(point, dict)
            or not {"x", "y", "t_ms"} <= point.keys()
            or point.keys() - {"x", "y", "t_ms", "z", "confidence"}
        ):
            raise ValidationError(
                "Each point needs x, y and t_ms. Depth and confidence are optional."
            )
        if not all(finite_number(point[axis], 0, 1) for axis in ("x", "y")):
            raise ValidationError("X and y must be normalized to the range 0–1.")
        if "z" in point and not finite_number(point["z"], -1, 1):
            raise ValidationError("Depth must be in the range −1–1.")
        if "confidence" in point and not finite_number(point["confidence"], 0, 1):
            raise ValidationError("Tracking confidence must be in the range 0–1.")
        time = point["t_ms"]
        if type(time) is not int or not max(0, previous) <= time <= 2_147_483_647:
            raise ValidationError("Point times must be ordered, non-negative integer milliseconds.")
        previous = time
    if value[0]["t_ms"] != 0:
        raise ValidationError("Stroke-relative time must start at zero.")


def candidates(value):
    if not isinstance(value, list) or len(value) > 10:
        raise ValidationError("Provide a list of up to ten candidates.")
    bounded_json(value, 16_384)
    for candidate in value:
        if (
            not isinstance(candidate, dict)
            or candidate.keys() - {"text", "confidence"}
            or not isinstance(candidate.get("text"), str)
            or len(candidate["text"]) > 500
        ):
            raise ValidationError("A candidate needs text of up to 500 characters.")
        score = candidate.get("confidence")
        if score is not None and not finite_number(score, 0, 1):
            raise ValidationError("Candidate confidence must be in the range 0–1.")


def boxes(value):
    if not isinstance(value, list) or len(value) > 256:
        raise ValidationError("Provide a list of up to 256 bounding boxes.")
    bounded_json(value, 65_536)
    for box in value:
        if (
            not isinstance(box, dict)
            or set(box) != {"x", "y", "width", "height"}
            or not all(finite_number(number, 0, 1) for number in box.values())
        ):
            raise ValidationError("A box requires normalized x, y, width and height.")
        if (
            not box["width"]
            or not box["height"]
            or box["x"] + box["width"] > 1
            or box["y"] + box["height"] > 1
        ):
            raise ValidationError("A box must have positive dimensions and fit within the image.")
