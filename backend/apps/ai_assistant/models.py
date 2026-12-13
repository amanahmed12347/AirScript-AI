from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q

from apps.core.choices import AIMode, Provider
from apps.core.models import Record, text_field


class AICorrection(Record):
    class Status(models.TextChoices):
        SUGGESTED = "suggested"
        ACCEPTED = "accepted"
        REJECTED = "rejected"

    recognition_result = models.ForeignKey(
        "recognition.RecognitionResult",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    document = models.ForeignKey(
        "documents.Document", on_delete=models.PROTECT, null=True, blank=True
    )
    original_text = text_field()
    suggested_text = text_field()
    accepted_text = text_field()
    provider = models.CharField(max_length=24, choices=Provider.choices)
    provider_model = models.CharField(max_length=120, blank=True, default="")
    mode = models.CharField(max_length=16, choices=AIMode.choices, default=AIMode.OFFLINE_ONLY)
    duration_ms = models.PositiveIntegerField(null=True, blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.SUGGESTED)
    consent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(recognition_result__isnull=False, document__isnull=True)
                | Q(recognition_result__isnull=True, document__isnull=False),
                name="correction_one_source",
            ),
            models.CheckConstraint(
                condition=~Q(provider__in=["openrouter", "gemini"])
                | (Q(consent_at__isnull=False) & ~Q(mode="offline_only")),
                name="correction_online_consent",
            ),
            models.CheckConstraint(
                condition=Q(status="accepted") | Q(accepted_text=""),
                name="correction_accepted_text",
            ),
        ]

    def clean(self):
        if bool(self.recognition_result_id) == bool(self.document_id):
            raise ValidationError("Provide exactly one correction source.")
        if self.provider in Provider.online() and (
            not self.consent_at or self.mode == AIMode.OFFLINE_ONLY
        ):
            raise ValidationError(
                {"consent_at": "Online suggestions require explicit consent and an online mode."}
            )
        if self._state.adding:
            original = (
                self.recognition_result.predicted_text
                if self.recognition_result_id
                else self.document.content
            )
            if original != self.original_text:
                raise ValidationError(
                    {"original_text": "Original text must match its source at creation."}
                )
        self.protect_fields(
            "recognition_result_id",
            "document_id",
            "original_text",
            "suggested_text",
            "provider",
            "provider_model",
            "mode",
            "consent_at",
            "duration_ms",
        )
