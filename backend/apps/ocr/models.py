from django.core.exceptions import ValidationError
from django.db import models

from apps.core.models import (
    Record,
    StoredAsset,
    confidence_check,
    confidence_field,
    require_same_workspace,
    text_field,
    validate_asset,
)
from apps.core.validators import boxes


class OCRResult(Record):
    class Engine(models.TextChoices):
        TESSERACT = "tesseract"
        PADDLE = "paddleocr"
        TROCR = "trocr"

    class Status(models.TextChoices):
        PENDING = "pending"
        COMPLETED = "completed"
        FAILED = "failed"

    image = models.ForeignKey(StoredAsset, on_delete=models.PROTECT)
    session = models.ForeignKey(
        "airwriting.WritingSession", on_delete=models.SET_NULL, null=True, blank=True
    )
    engine = models.CharField(max_length=12, choices=Engine.choices)
    extracted_text = text_field()
    confidence = confidence_field()
    duration_ms = models.PositiveIntegerField(null=True, blank=True)
    model = models.ForeignKey(
        "model_registry.ModelVersion", on_delete=models.PROTECT, null=True, blank=True
    )
    boxes = models.JSONField(default=list, blank=True, validators=[boxes])
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)

    class Meta:
        indexes = [models.Index(fields=["image", "created_at"], name="ocr_image_created")]
        constraints = [confidence_check("ocr_confidence_bound")]

    def clean(self):
        if not isinstance(self.boxes, list):
            raise ValidationError({"boxes": "Use a list of OCR bounding boxes."})
        if self.image_id:
            workspace_id = self.image.workspace_id
            validate_asset(self.image, workspace_id, {StoredAsset.Category.OCR_INPUT}, "image")
            if self.session_id:
                require_same_workspace(workspace_id, self.session.workspace_id, "session")
            if self.model_id:
                require_same_workspace(workspace_id, self.model.workspace_id, "model")
