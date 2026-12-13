from django.db import models

from apps.core.models import Record, confidence_check, confidence_field, require_same_workspace


class GestureEvent(Record):
    class Label(models.TextChoices):
        START = "start_writing"
        STOP = "stop_writing"
        CONFIRM = "confirm"
        SPACE = "space"
        DELETE = "delete"
        CLEAR = "clear"

    session = models.ForeignKey("airwriting.WritingSession", on_delete=models.CASCADE)
    label = models.CharField(max_length=24, choices=Label.choices)
    relative_ms = models.PositiveIntegerField()
    confidence = confidence_field()
    model = models.ForeignKey(
        "model_registry.ModelVersion", on_delete=models.PROTECT, null=True, blank=True
    )
    action = models.CharField(max_length=40, blank=True, default="")

    class Meta:
        indexes = [models.Index(fields=["session", "relative_ms"], name="gesture_session_time")]
        constraints = [confidence_check("gesture_confidence_bound")]

    def clean(self):
        if self.model_id and self.session_id:
            require_same_workspace(self.session.workspace_id, self.model.workspace_id, "model")
