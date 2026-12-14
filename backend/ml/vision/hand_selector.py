"""Stable, connection-local hand selection.

Tracking identifiers are temporary identifiers scoped to one detector stream.
They are assigned by nearest index-fingertip continuity and handedness, never by
the order in which MediaPipe returns hands.  No identity recognition is
performed.
"""

MATCH_DISTANCE = 0.22
TRACK_TTL_SECONDS = 1.0


def _tip(hand):
    return hand["landmarks"][8]


def _distance(a, b):
    dx = a["x"] - b["x"]
    dy = a["y"] - b["y"]
    return (dx * dx + dy * dy) ** 0.5


class HandSelector:
    def __init__(self):
        self.tracks = {}
        self.next_id = 1

    def reset(self):
        self.tracks.clear()
        self.next_id = 1

    def assign(self, detections, timestamp):
        """Assign durable ids before selection.

        Handedness labels are matched when possible; spatial continuity decides
        between same-handed observations and ambiguous labels.
        """
        now = timestamp
        self.tracks = {
            key: value
            for key, value in self.tracks.items()
            if now - value["last_seen"] <= TRACK_TTL_SECONDS
        }
        available = set(self.tracks)
        assigned = []
        ordered = sorted(
            enumerate(detections),
            key=lambda item: -item[1]["handedness_score"],
        )
        for _, detection in ordered:
            tip = _tip(detection)
            candidates = []
            for tracking_id in available:
                track = self.tracks[tracking_id]
                distance = _distance(tip, track["tip"])
                label_penalty = 0.0 if track["handedness"] == detection["handedness"] else 1.0
                if distance <= MATCH_DISTANCE or label_penalty == 0:
                    candidates.append((label_penalty, distance, tracking_id))
            tracking_id = None
            if candidates:
                label_penalty, distance, candidate = min(candidates)
                if label_penalty == 0 or distance <= MATCH_DISTANCE:
                    tracking_id = candidate
            if tracking_id is None:
                tracking_id = self.next_id
                self.next_id += 1
            else:
                available.discard(tracking_id)
            self.tracks[tracking_id] = {
                "handedness": detection["handedness"],
                "tip": tip,
                "last_seen": now,
            }
            assigned.append({**detection, "tracking_id": tracking_id})
        return assigned

    def active(self, hands, preference, previous_active):
        """Choose the active hand without switching on detection order."""
        matches = [
            hand
            for hand in hands
            if preference == "AUTO" or hand["handedness"] == preference
        ]
        preferred_available = bool(matches) or preference == "AUTO"
        if not matches:
            return None, preferred_available
        if previous_active is not None:
            for hand in matches:
                if hand["tracking_id"] == previous_active:
                    return hand, preferred_available
        best = max(matches, key=lambda hand: hand["handedness_score"])
        return best, preferred_available
