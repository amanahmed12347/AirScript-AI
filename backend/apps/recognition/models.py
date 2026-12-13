from django.core.exceptions import ValidationError
from django.db import models

from apps.core.models import (
    Record,
    confidence_check,
    confidence_field,
    require_same_workspace,
    text_field,
)
from apps.core.validators import candidates


class RecognitionResult(Record):
    class Kind(models.TextChoices):
        CHARACTER = "character"
        WORD = "word"
        SENTENCE = "sentence"

    class Engine(models.TextChoices):
        CNN = "cnn"
        BILSTM = "bilstm"
        CRNN = "crnn"
        OCR = "ocr"
        HYBRID = "hybrid"

    session = models.ForeignKey("airwriting.WritingSession", on_delete=models.CASCADE)
    kind = models.CharField(max_length=12, choices=Kind.choices)
    predicted_text = text_field()
    candidates = models.JSONField(default=list, blank=True, validators=[candidates])
    confidence = confidence_field()
    engine = models.CharField(max_length=12, choices=Engine.choices)
    model = models.ForeignKey(
        "model_registry.ModelVersion", on_delete=models.PROTECT, null=True, blank=True
    )
    duration_ms = models.PositiveIntegerField(null=True, blank=True)
    accepted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["session", "created_at"], name="recognition_session_created")
        ]
        constraints = [confidence_check("recognition_confidence_bound")]

    def clean(self):
        if not isinstance(self.candidates, list):
            raise ValidationError({"candidates": "Use a list of recognition candidates."})
        if self.model_id and self.session_id:
            require_same_workspace(self.session.workspace_id, self.model.workspace_id, "model")
        self.protect_fields(
            "session_id",
            "kind",
            "predicted_text",
            "candidates",
            "confidence",
            "engine",
            "model_id",
            "duration_ms",
        )
