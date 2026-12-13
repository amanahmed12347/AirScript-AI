from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q

from apps.core.models import Record, StoredAsset, text_field, validate_asset
from apps.core.validators import trajectory


class WritingSession(Record):
    class Status(models.TextChoices):
        CREATED = "created"
        ACTIVE = "active"
        PAUSED = "paused"
        COMPLETED = "completed"
        CANCELLED = "cancelled"

    workspace = models.ForeignKey("core.Workspace", on_delete=models.PROTECT)
    drawing_asset = models.ForeignKey(
        StoredAsset,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    title = models.CharField(max_length=160)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.CREATED)
    raw_text = text_field()
    final_text = text_field()
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["workspace", "-created_at"], name="writing_workspace_created"),
            models.Index(
                fields=["workspace", "status", "-created_at"], name="writing_status_created"
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(status="created", started_at__isnull=True, completed_at__isnull=True)
                    | Q(
                        status__in=["active", "paused"],
                        started_at__isnull=False,
                        completed_at__isnull=True,
                    )
                    | Q(status="completed", started_at__isnull=False, completed_at__isnull=False)
                    | Q(status="cancelled", completed_at__isnull=False)
                ),
                name="writing_lifecycle_dates",
            ),
            models.CheckConstraint(
                condition=Q(completed_at__isnull=True)
                | Q(started_at__isnull=True)
                | Q(completed_at__gte=models.F("started_at")),
                name="writing_date_order",
            ),
        ]

    def clean(self):
        validate_asset(
            self.drawing_asset, self.workspace_id, {StoredAsset.Category.DRAWING}, "drawing_asset"
        )


class Stroke(Record):
    session = models.ForeignKey(WritingSession, on_delete=models.CASCADE, related_name="strokes")
    sequence = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    points = models.JSONField(validators=[trajectory])
    start_ms = models.PositiveIntegerField()
    duration_ms = models.PositiveIntegerField()
    point_count = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(2048)]
    )
    schema_version = models.PositiveSmallIntegerField(default=1, choices=[(1, "Normalized XY v1")])

    class Meta:
        ordering = ["sequence"]
        constraints = [
            models.UniqueConstraint(fields=["session", "sequence"], name="stroke_unique_sequence"),
            models.CheckConstraint(
                condition=Q(sequence__gte=1, point_count__range=(1, 2048), schema_version=1),
                name="stroke_basic_bounds",
            ),
        ]

    def clean(self):
        if isinstance(self.points, list) and self.point_count != len(self.points):
            raise ValidationError({"point_count": "Point count must match the trajectory."})
        if (
            isinstance(self.points, list)
            and self.points
            and isinstance(self.points[-1], dict)
            and self.points[-1].get("t_ms") != self.duration_ms
        ):
            raise ValidationError({"duration_ms": "Duration must match the last point time."})
