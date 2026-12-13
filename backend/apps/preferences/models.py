from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q

from apps.core.choices import AIMode, Provider
from apps.core.models import Record
from apps.recognition.models import RecognitionResult


class UserPreference(Record):
    class Theme(models.TextChoices):
        DARK = "dark"
        LIGHT = "light"

    class Hand(models.TextChoices):
        LEFT = "left"
        RIGHT = "right"

    class Camera(models.TextChoices):
        SYSTEM = "system"
        FRONT = "front"
        REAR = "rear"

    workspace = models.OneToOneField(
        "core.Workspace", on_delete=models.PROTECT, related_name="preferences"
    )
    theme = models.CharField(max_length=8, choices=Theme.choices, default=Theme.DARK)
    preferred_hand = models.CharField(max_length=8, choices=Hand.choices, default=Hand.RIGHT)
    camera_preference = models.CharField(
        max_length=12, choices=Camera.choices, default=Camera.SYSTEM
    )
    drawing_thickness = models.PositiveSmallIntegerField(
        default=4,
        validators=[MinValueValidator(1), MaxValueValidator(24)],
    )
    recognition_mode = models.CharField(
        max_length=12,
        choices=RecognitionResult.Kind.choices,
        default=RecognitionResult.Kind.CHARACTER,
    )
    ai_mode = models.CharField(max_length=16, choices=AIMode.choices, default=AIMode.OFFLINE_ONLY)
    selected_provider = models.CharField(
        max_length=24, choices=Provider.choices, default=Provider.QWEN
    )
    text_correction = models.BooleanField(default=True)
    retention_days = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(3650)],
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(drawing_thickness__range=(1, 24)),
                name="preferences_thickness_bound",
            ),
            models.CheckConstraint(
                condition=Q(retention_days__isnull=True) | Q(retention_days__range=(1, 3650)),
                name="preferences_retention_bound",
            ),
            models.CheckConstraint(
                condition=~Q(ai_mode="offline_only")
                | Q(selected_provider__in=["local_qwen", "local_dictionary"]),
                name="preferences_offline_provider",
            ),
        ]
