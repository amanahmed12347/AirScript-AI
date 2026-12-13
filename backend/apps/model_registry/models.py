from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q

from apps.core.models import Record, StoredAsset, require_same_workspace, validate_asset
from apps.core.validators import basename, bounded_object, finite_number, sha256_validator
from apps.training.models import ModelType, TrainingJob


class ModelVersion(Record):
    class Format(models.TextChoices):
        PYTORCH = "pytorch"
        SAFETENSORS = "safetensors"
        GGUF = "gguf"

    class Status(models.TextChoices):
        REGISTERED = "registered"
        ACTIVE = "active"
        ARCHIVED = "archived"

    workspace = models.ForeignKey("core.Workspace", on_delete=models.PROTECT)
    name = models.CharField(max_length=120)
    version = models.CharField(max_length=32)
    model_type = models.CharField(max_length=24, choices=ModelType.choices)
    architecture = models.CharField(max_length=80)
    framework = models.CharField(max_length=40)
    artifact = models.ForeignKey(StoredAsset, on_delete=models.PROTECT, null=True, blank=True)
    artifact_sha256 = models.CharField(
        max_length=64, blank=True, default="", validators=[sha256_validator]
    )
    artifact_bytes = models.PositiveBigIntegerField(
        null=True, blank=True, validators=[MinValueValidator(1)]
    )
    artifact_label = models.CharField(max_length=255, blank=True, default="", validators=[basename])
    artifact_format = models.CharField(max_length=16, choices=Format.choices)
    quantization = models.CharField(max_length=32, blank=True, default="")
    dataset_version = models.ForeignKey(
        "datasets.DatasetVersion", on_delete=models.PROTECT, null=True, blank=True
    )
    training_job = models.OneToOneField(
        TrainingJob,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="output",
    )
    evaluation = models.JSONField(default=dict, blank=True, validators=[bounded_object])
    runtime_config = models.JSONField(default=dict, blank=True, validators=[bounded_object])
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.REGISTERED)
    activated_at = models.DateTimeField(null=True, blank=True)
    metadata_verified = models.BooleanField(default=False)
    inference_tested = models.BooleanField(default=False)
    integrated = models.BooleanField(default=False)
    trained = models.BooleanField(default=False)
    evaluated = models.BooleanField(default=False)

    class Meta:
        indexes = [
            models.Index(
                fields=["workspace", "model_type", "status"], name="model_workspace_status"
            )
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["workspace", "name", "version"], name="model_unique_version"
            ),
            models.CheckConstraint(
                condition=~Q(status="active")
                | Q(activated_at__isnull=False, metadata_verified=True, integrated=True),
                name="model_activation_evidence",
            ),
            models.CheckConstraint(
                condition=Q(artifact_bytes__isnull=True) | Q(artifact_bytes__gte=1),
                name="model_artifact_size",
            ),
        ]

    def clean(self):
        if not isinstance(self.evaluation, dict) or not isinstance(self.runtime_config, dict):
            raise ValidationError("Evaluation and runtime metadata must be JSON objects.")
        validate_asset(
            self.artifact, self.workspace_id, {StoredAsset.Category.CHECKPOINT}, "artifact"
        )
        if self.artifact_id and (
            self.artifact.sha256 != self.artifact_sha256
            or self.artifact.byte_size != self.artifact_bytes
        ):
            raise ValidationError(
                {"artifact": "Artifact size and digest must match its asset record."}
            )
        if self.metadata_verified and (not self.artifact_sha256 or not self.artifact_bytes):
            raise ValidationError("Verified metadata requires an artifact size and checksum.")
        if self.dataset_version_id:
            require_same_workspace(
                self.workspace_id, self.dataset_version.dataset.workspace_id, "dataset_version"
            )
            if self.dataset_version.status != self.dataset_version.Status.PUBLISHED:
                raise ValidationError(
                    {"dataset_version": "Model provenance requires a published snapshot."}
                )
        if self.training_job_id:
            job = TrainingJob.objects.get(pk=self.training_job_id)
            if (
                job.dataset_version_id != self.dataset_version_id
                or job.model_type != self.model_type
                or job.status != TrainingJob.Status.COMPLETED
                or not self.trained
            ):
                raise ValidationError(
                    {"training_job": "Output must match a completed job and its dataset."}
                )
        if isinstance(self.runtime_config, dict) and self.runtime_config:
            if self.model_type != ModelType.LANGUAGE:
                raise ValidationError(
                    {"runtime_config": "Runtime metadata is reserved for language models."}
                )
            bounds = {
                "context_size": (1, 32768),
                "max_tokens": (1, 32768),
                "temperature": (0, 2),
                "threads": (1, 256),
                "gpu_layers": (0, 256),
            }
            for key, value in self.runtime_config.items():
                if (
                    key not in bounds
                    or not finite_number(value, *bounds[key])
                    or (key != "temperature" and type(value) is not int)
                ):
                    raise ValidationError(
                        {"runtime_config": "Runtime metadata contains an invalid setting."}
                    )
            if self.runtime_config.get("max_tokens", 1) > self.runtime_config.get(
                "context_size", 32768
            ):
                raise ValidationError({"runtime_config": "Token budget cannot exceed the context."})
        self.protect_fields(
            "workspace_id",
            "name",
            "version",
            "model_type",
            "architecture",
            "framework",
            "artifact_id",
            "artifact_sha256",
            "artifact_bytes",
            "artifact_label",
            "artifact_format",
            "quantization",
            "dataset_version_id",
            "training_job_id",
        )
