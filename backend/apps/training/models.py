from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import F, Q

from apps.core.models import Record
from apps.core.validators import bounded_object
from apps.datasets.models import DatasetVersion, DatasetVersionSample


class ModelType(models.TextChoices):
    GESTURE = "gesture_classifier"
    CNN = "character_cnn"
    BILSTM = "trajectory_bilstm"
    CRNN = "word_crnn"
    OCR = "handwriting_ocr"
    LANGUAGE = "language_model"


class TrainingJob(Record):
    class Status(models.TextChoices):
        QUEUED = "queued"
        RUNNING = "running"
        COMPLETED = "completed"
        FAILED = "failed"
        CANCELLED = "cancelled"

    class Device(models.TextChoices):
        CPU = "cpu"
        CUDA = "cuda"

    dataset_version = models.ForeignKey(DatasetVersion, on_delete=models.PROTECT)
    model_type = models.CharField(max_length=24, choices=ModelType.choices)
    configuration = models.JSONField(default=dict, blank=True, validators=[bounded_object])
    seed = models.PositiveBigIntegerField(null=True, blank=True)
    device = models.CharField(max_length=12, choices=Device.choices, default=Device.CPU)
    current_epoch = models.PositiveIntegerField(default=0)
    total_epochs = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    progress = models.PositiveSmallIntegerField(default=0, validators=[MaxValueValidator(100)])
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.QUEUED)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    error_summary = models.CharField(max_length=500, blank=True, default="")

    class Meta:
        indexes = [models.Index(fields=["status", "created_at"], name="training_status_created")]
        constraints = [
            models.CheckConstraint(
                condition=Q(
                    total_epochs__gte=1, current_epoch__lte=F("total_epochs"), progress__lte=100
                ),
                name="training_progress_bound",
            ),
            models.CheckConstraint(
                condition=(
                    Q(status="queued", started_at__isnull=True, completed_at__isnull=True)
                    | Q(status="running", started_at__isnull=False, completed_at__isnull=True)
                    | Q(
                        status="completed",
                        started_at__isnull=False,
                        completed_at__isnull=False,
                        progress=100,
                        current_epoch=F("total_epochs"),
                    )
                    | Q(status="failed", started_at__isnull=False, completed_at__isnull=False)
                    | Q(status="cancelled", completed_at__isnull=False)
                ),
                name="training_lifecycle_dates",
            ),
            models.CheckConstraint(
                condition=Q(completed_at__isnull=True)
                | Q(started_at__isnull=True)
                | Q(completed_at__gte=F("started_at")),
                name="training_date_order",
            ),
        ]

    def clean(self):
        if not isinstance(self.configuration, dict):
            raise ValidationError({"configuration": "Use a JSON object."})
        if (
            self.dataset_version_id
            and self.dataset_version.status != DatasetVersion.Status.PUBLISHED
        ):
            raise ValidationError({"dataset_version": "Training requires a published snapshot."})
        self.protect_fields("dataset_version_id", "model_type")


class TrainingMetric(Record):
    job = models.ForeignKey(TrainingJob, on_delete=models.CASCADE)
    step = models.PositiveIntegerField()
    name = models.CharField(max_length=50)
    value = models.DecimalField(max_digits=22, decimal_places=10)
    split = models.CharField(max_length=12, choices=DatasetVersionSample.Split.choices)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["job", "step", "name", "split"], name="training_metric_unique"
            ),
        ]
