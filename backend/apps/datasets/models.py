from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models, transaction
from django.db.models import Q

from apps.core.models import Record, StoredAsset, text_field, validate_asset
from apps.core.validators import sha256_validator


class Dataset(Record):
    class Kind(models.TextChoices):
        GESTURE = "gesture"
        CHARACTER = "character"
        TRAJECTORY = "trajectory"
        WORD = "word"
        OCR = "ocr"
        TEXT_CORRECTION = "text_correction"

    class Status(models.TextChoices):
        DRAFT = "draft"
        ACTIVE = "active"
        ARCHIVED = "archived"

    workspace = models.ForeignKey("core.Workspace", on_delete=models.PROTECT)
    name = models.CharField(max_length=120)
    description = text_field(4000)
    kind = models.CharField(max_length=24, choices=Kind.choices)
    language = models.CharField(max_length=24, blank=True, default="")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT)

    class Meta:
        indexes = [models.Index(fields=["workspace", "kind"], name="dataset_workspace_kind")]
        constraints = [
            models.UniqueConstraint(fields=["workspace", "name"], name="dataset_unique_name")
        ]


class DatasetSample(Record):
    class Quality(models.TextChoices):
        PENDING = "pending"
        APPROVED = "approved"
        REJECTED = "rejected"

    class Origin(models.TextChoices):
        USER = "user_collected"
        SYNTHETIC = "synthetic"
        AUGMENTED = "augmented"
        IMPORTED = "imported"

    dataset = models.ForeignKey(Dataset, on_delete=models.CASCADE)
    label = models.CharField(max_length=255)
    drawing_asset = models.ForeignKey(
        StoredAsset, on_delete=models.PROTECT, related_name="+", null=True, blank=True
    )
    trajectory_asset = models.ForeignKey(
        StoredAsset, on_delete=models.PROTECT, related_name="+", null=True, blank=True
    )
    recording_key = models.CharField(max_length=64, blank=True, default="")
    writer_key = models.CharField(max_length=64, blank=True, default="")
    source = models.ForeignKey("self", on_delete=models.PROTECT, null=True, blank=True)
    quality = models.CharField(max_length=12, choices=Quality.choices, default=Quality.PENDING)
    origin = models.CharField(max_length=16, choices=Origin.choices)
    provenance = models.CharField(max_length=255, blank=True, default="")
    consent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["dataset", "label"], name="dataset_sample_label")]
        constraints = [
            models.CheckConstraint(
                condition=~Q(origin="user_collected") | Q(consent_at__isnull=False),
                name="sample_user_consent",
            ),
            models.CheckConstraint(
                condition=Q(origin="augmented", source__isnull=False)
                | (~Q(origin="augmented") & Q(source__isnull=True)),
                name="sample_augmentation_source",
            ),
        ]

    def clean(self):
        if self.origin == self.Origin.USER and self.consent_at is None:
            raise ValidationError(
                {"consent_at": "User-collected ground truth requires recorded consent."}
            )
        if self.origin == self.Origin.AUGMENTED:
            if (
                not self.source_id
                or self.source_id == self.pk
                or self.source.dataset_id != self.dataset_id
                or self.source.origin == self.Origin.AUGMENTED
            ):
                raise ValidationError({"source": "Select an original sample in the same dataset."})
        elif self.source_id:
            raise ValidationError({"source": "Source is reserved for augmentation lineage."})
        if not self.dataset_id:
            return
        owner = self.dataset.workspace_id
        validate_asset(
            self.drawing_asset,
            owner,
            {StoredAsset.Category.SAMPLE, StoredAsset.Category.DRAWING},
            "drawing_asset",
        )
        validate_asset(
            self.trajectory_asset, owner, {StoredAsset.Category.TRAJECTORY}, "trajectory_asset"
        )
        self.protect_fields("dataset_id", "source_id", "origin")


class DatasetVersion(Record):
    class Status(models.TextChoices):
        DRAFT = "draft"
        PUBLISHED = "published"

    dataset = models.ForeignKey(Dataset, on_delete=models.PROTECT)
    number = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    manifest = models.ForeignKey(StoredAsset, on_delete=models.PROTECT)
    manifest_sha256 = models.CharField(max_length=64, validators=[sha256_validator])
    sample_count = models.PositiveIntegerField(default=0)
    split_strategy = models.CharField(
        max_length=16, default="grouped", choices=[("grouped", "Grouped")]
    )
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["dataset", "number"], name="dataset_version_number"),
            models.CheckConstraint(condition=Q(number__gte=1), name="dataset_version_positive"),
            models.CheckConstraint(
                condition=Q(status="draft", sample_count=0)
                | Q(status="published", sample_count__gte=1),
                name="dataset_version_state",
            ),
        ]

    def save(self, *args, **kwargs):
        if self._state.adding:
            return super().save(*args, **kwargs)
        with transaction.atomic():
            DatasetVersion.objects.select_for_update().get(pk=self.pk)
            return super().save(*args, **kwargs)

    def clean(self):
        if (
            not self._state.adding
            and DatasetVersion.objects.filter(pk=self.pk, status=self.Status.PUBLISHED).exists()
        ):
            raise ValidationError("Published dataset versions are immutable.")
        if self.dataset_id and self.manifest_id:
            validate_asset(
                self.manifest,
                self.dataset.workspace_id,
                {StoredAsset.Category.MANIFEST},
                "manifest",
            )
            if self.manifest.sha256 != self.manifest_sha256:
                raise ValidationError(
                    {"manifest_sha256": "The checksum must match the manifest asset."}
                )
        if self.status == self.Status.PUBLISHED:
            if (
                not self.pk
                or self.sample_count < 1
                or self.memberships.count() != self.sample_count
            ):
                raise ValidationError("Publish versions through the snapshot service.")


class DatasetVersionSample(Record):
    class Split(models.TextChoices):
        TRAIN = "train"
        VALIDATION = "validation"
        TEST = "test"

    version = models.ForeignKey(
        DatasetVersion, on_delete=models.PROTECT, related_name="memberships"
    )
    sample = models.ForeignKey(DatasetSample, on_delete=models.PROTECT)
    split = models.CharField(max_length=12, choices=Split.choices)
    label = models.CharField(max_length=255)
    writer_key = models.CharField(max_length=64, blank=True, default="")
    recording_key = models.CharField(max_length=64, blank=True, default="")
    lineage = models.UUIDField()
    origin = models.CharField(max_length=16, choices=DatasetSample.Origin.choices)
    provenance = models.CharField(max_length=255, blank=True, default="")
    consent_at = models.DateTimeField(null=True, blank=True)
    drawing_asset = models.ForeignKey(
        StoredAsset, on_delete=models.PROTECT, related_name="+", null=True, blank=True
    )
    trajectory_asset = models.ForeignKey(
        StoredAsset, on_delete=models.PROTECT, related_name="+", null=True, blank=True
    )

    class Meta:
        indexes = [models.Index(fields=["version", "split"], name="version_membership_split")]
        constraints = [
            models.UniqueConstraint(fields=["version", "sample"], name="version_unique_membership"),
            models.CheckConstraint(
                condition=Q(split__in=["train", "validation", "test"]), name="version_sample_split"
            ),
        ]

    def save(self, *args, **kwargs):
        with transaction.atomic():
            if self.version_id:
                current = (
                    DatasetVersion.objects.select_for_update().filter(pk=self.version_id).first()
                )
                if current and current.status == DatasetVersion.Status.PUBLISHED:
                    raise ValidationError("A published snapshot cannot gain or change membership.")
            if not self._state.adding:
                self.protect_fields("version_id")
            return super().save(*args, **kwargs)

    def clean(self):
        if self.version_id and self.sample_id and self.version.dataset_id != self.sample.dataset_id:
            raise ValidationError({"sample": "The snapshot and sample must share a dataset."})
