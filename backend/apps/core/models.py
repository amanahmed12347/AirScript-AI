from uuid import uuid4

from django.core.exceptions import ObjectDoesNotExist, ValidationError
from django.core.validators import MaxLengthValidator, MaxValueValidator, MinValueValidator
from django.db import models, router
from django.db.models import Q

from .validators import basename, sha256_validator


class Record(models.Model):
    public_id = models.UUIDField(default=uuid4, unique=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        # MySQL arbitrates uniqueness, including concurrent writes.
        try:
            self.full_clean(validate_unique=False, validate_constraints=False)
        except ObjectDoesNotExist as error:
            raise ValidationError("A related record does not exist.") from error
        return super().save(*args, **kwargs)

    def protect_fields(self, *names):
        if not self._state.adding:
            alias = router.db_for_read(type(self), instance=self)
            previous = (
                type(self)._base_manager.using(alias).filter(pk=self.pk).values(*names).first()
            )
            if previous and any(previous[name] != getattr(self, name) for name in names):
                raise ValidationError("Recorded source metadata is immutable.")


def text_field(limit=16_000):
    return models.TextField(blank=True, default="", validators=[MaxLengthValidator(limit)])


def confidence_field():
    return models.DecimalField(
        max_digits=6,
        decimal_places=5,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(1)],
    )


def confidence_check(name):
    return models.CheckConstraint(
        condition=Q(confidence__isnull=True) | Q(confidence__gte=0, confidence__lte=1),
        name=name,
    )


class Workspace(Record):
    LOCAL = "local"
    slug = models.CharField(max_length=16, default=LOCAL, unique=True, choices=[(LOCAL, "Local")])

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(slug="local"), name="workspace_only_local")
        ]


class StoredAsset(Record):
    class Category(models.TextChoices):
        DRAWING = "drawing"
        OCR_INPUT = "ocr_input"
        SAMPLE = "dataset_sample"
        TRAJECTORY = "trajectory"
        MANIFEST = "dataset_manifest"
        CHECKPOINT = "model_checkpoint"
        REPORT = "evaluation_report"

    class Status(models.TextChoices):
        ACTIVE = "active"
        ARCHIVED = "archived"

    MAX_BYTES = 8 * 1024**3
    workspace = models.ForeignKey(Workspace, on_delete=models.PROTECT)
    category = models.CharField(max_length=24, choices=Category.choices)
    storage_key = models.CharField(max_length=39, unique=True, editable=False)
    original_name = models.CharField(max_length=255, blank=True, default="", validators=[basename])
    media_type = models.CharField(max_length=100)
    byte_size = models.PositiveBigIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(MAX_BYTES)]
    )
    sha256 = models.CharField(max_length=64, validators=[sha256_validator])
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.ACTIVE)

    class Meta:
        indexes = [models.Index(fields=["workspace", "category"], name="asset_workspace_category")]
        constraints = [
            models.CheckConstraint(
                condition=Q(byte_size__gte=1, byte_size__lte=8 * 1024**3),
                name="asset_size_bound",
            ),
            models.CheckConstraint(
                condition=Q(status__in=["active", "archived"]), name="asset_status"
            ),
        ]

    def clean(self):
        expected = f"assets/{self.public_id.hex}"
        if self.storage_key and self.storage_key != expected:
            raise ValidationError({"storage_key": "Asset keys are generated from the public ID."})
        self.storage_key = expected
        self.protect_fields(
            "public_id", "workspace_id", "category", "storage_key", "byte_size", "sha256"
        )


def validate_asset(asset, workspace_id, categories, field):
    if asset and (asset.workspace_id != workspace_id or asset.category not in categories):
        raise ValidationError(
            {field: "Choose an asset of the expected category in this workspace."}
        )


def require_same_workspace(workspace_id, related_workspace_id, field):
    if workspace_id != related_workspace_id:
        raise ValidationError({field: "Related records must belong to the same workspace."})
