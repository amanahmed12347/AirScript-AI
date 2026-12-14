"""Lightweight, time-aware exponential smoothing for fingertip landmarks.

Raw MediaPipe landmarks can jitter.  A first-order exponential filter is used
because it is dependency-free, bounded and cheap on a two-core CPU.  The weight
is derived from elapsed time, so variable frame intervals do not change the
effective time constant.  Raw coordinates are always preserved separately.

Levels are deliberately conservative.  With the default 10 FPS pipeline:

- LOW uses a 50 ms time constant and follows intentional movement closely.
- MEDIUM uses 100 ms and is the proposed default.
- HIGH uses 200 ms for a visibly steadier but less responsive marker.
"""

from math import exp

from .landmark_schema import FINGERTIPS

LEVELS = ("OFF", "LOW", "MEDIUM", "HIGH")
TIME_CONSTANTS = {
    "OFF": 0.0,
    "LOW": 0.05,
    "MEDIUM": 0.10,
    "HIGH": 0.20,
}
MIN_DT = 1 / 240
MAX_DT = 0.5


class FingertipSmoother:
    def __init__(self, level="MEDIUM"):
        if level not in TIME_CONSTANTS:
            raise ValueError("invalid_smoothing_level")
        self.level = level
        self.states = {}
        self.last_timestamp = None

    def reset(self):
        self.states.clear()
        self.last_timestamp = None

    def alpha(self, timestamp):
        if self.level == "OFF":
            return 1.0
        if self.last_timestamp is None:
            dt = 1 / 10
        else:
            dt = min(MAX_DT, max(MIN_DT, timestamp - self.last_timestamp))
        return 1.0 - exp(-dt / TIME_CONSTANTS[self.level])

    def update_hand(self, tracking_id, landmarks, timestamp, alpha=None):
        """Return smoothed copies of a hand's fingertips.

        The result is keyed by landmark index.  Only fingertips are filtered;
        full raw landmarks stay available to the renderer and diagnostics.
        """
        if alpha is None:
            alpha = self.alpha(timestamp)
        smoothed = {}
        for position in FINGERTIPS.values():
            point = landmarks[position]
            key = (tracking_id, position)
            previous = self.states.get(key)
            values = {}
            for axis in ("x", "y", "z"):
                current = point[axis]
                if previous is None or alpha >= 1.0:
                    values[axis] = current
                else:
                    values[axis] = round(
                        previous[axis] + alpha * (current - previous[axis]), 5
                    )
            self.states[key] = values
            smoothed[position] = {
                "index": position,
                "x": values["x"],
                "y": values["y"],
                "z": values["z"],
            }
        self.last_timestamp = timestamp
        return smoothed

    def keep(self, tracking_ids):
        """Discard filters for hands that are no longer visible."""
        allowed = set(tracking_ids)
        for key in list(self.states):
            if key[0] not in allowed:
                del self.states[key]


def smooth_hands(hands, smoother, timestamp):
    """Return ``{tracking_id: {landmark_index: smoothed point}}``."""
    alpha = smoother.alpha(timestamp)
    result = {
        hand["tracking_id"]: smoother.update_hand(
            hand["tracking_id"], hand["landmarks"], timestamp, alpha
        )
        for hand in hands
    }
    smoother.keep(result)
    smoother.last_timestamp = timestamp
    return result
