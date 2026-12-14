"""Explicit hand-tracking states."""

from enum import StrEnum
from time import monotonic


class TrackingStatus(StrEnum):
    DISABLED = "disabled"
    INITIALIZING = "initializing"
    SEARCHING = "searching"
    TRACKING = "tracking"
    LOST = "lost"
    ERROR = "error"


class TrackingState:
    """Small state machine for one detector stream.

    Landmark payloads are only emitted for the current observation.  LOST and
    SEARCHING never carry stale landmark data.
    """

    def __init__(self, lost_seconds=0.75):
        self.lost_seconds = lost_seconds
        self.reset()

    def reset(self):
        self.status = TrackingStatus.SEARCHING
        self.lost_at = None
        self.error = None

    def observe(self, hands, active):
        now = monotonic()
        self.error = None
        if hands:
            self.status = TrackingStatus.TRACKING
            self.lost_at = None
        elif self.status == TrackingStatus.TRACKING:
            self.lost_at = now
            self.status = TrackingStatus.LOST
        elif self.lost_at is None or now - self.lost_at >= self.lost_seconds:
            self.status = TrackingStatus.SEARCHING
        return self.status

    def fail(self, code):
        self.status = TrackingStatus.ERROR
        self.error = code
        self.lost_at = None
        return self.status
