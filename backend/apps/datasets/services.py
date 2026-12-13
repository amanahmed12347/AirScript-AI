from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Dataset, DatasetSample, DatasetVersion, DatasetVersionSample


@transaction.atomic
def publish_version(dataset_id, number, manifest, splits):
    """Freeze explicit {sample PK: split} assignments in one transaction."""
    dataset = Dataset.objects.select_for_update().get(pk=dataset_id)
    if not 1 <= len(splits) <= 10_000:
        raise ValidationError("A snapshot requires 1–10,000 samples.")
    if set(splits.values()) - set(DatasetVersionSample.Split.values):
        raise ValidationError("Use train, validation or test for each sample.")
    samples = list(DatasetSample.objects.select_for_update().filter(dataset=dataset, pk__in=splits))
    if len(samples) != len(splits):
        raise ValidationError("Every sample must belong to the dataset.")
    sources = DatasetSample.objects.select_for_update().in_bulk(
        sorted({sample.source_id for sample in samples if sample.source_id})
    )
    version = DatasetVersion.objects.create(
        dataset=dataset,
        number=number,
        manifest=manifest,
        manifest_sha256=manifest.sha256,
    )
    groups = {}
    memberships = []
    for sample in samples:
        split = splits[sample.pk]
        source = sources.get(sample.source_id, sample)
        if (
            sample.quality != DatasetSample.Quality.APPROVED
            or source.quality != DatasetSample.Quality.APPROVED
        ):
            raise ValidationError("Snapshot samples and augmentation sources must be approved.")
        for row in (sample, source):
            for field in ("writer_key", "recording_key"):
                key = getattr(row, field)
                if key and groups.setdefault((field, key.casefold()), split) != split:
                    raise ValidationError(f"One {field} cannot appear in multiple splits.")
        if groups.setdefault(("lineage", source.public_id), split) != split:
            raise ValidationError("An augmentation lineage cannot span multiple splits.")
        memberships.append(
            DatasetVersionSample(
                version=version,
                sample=sample,
                split=split,
                label=sample.label,
                writer_key=sample.writer_key or source.writer_key,
                recording_key=sample.recording_key or source.recording_key,
                lineage=source.public_id,
                drawing_asset_id=sample.drawing_asset_id,
                trajectory_asset_id=sample.trajectory_asset_id,
                origin=sample.origin,
                provenance=sample.provenance or source.provenance,
                consent_at=sample.consent_at or source.consent_at,
            )
        )
    # All membership inputs above derive from locked, validated source records.
    DatasetVersionSample.objects.bulk_create(memberships, batch_size=200)
    version.sample_count = len(memberships)
    version.status = DatasetVersion.Status.PUBLISHED
    version.save(update_fields=["sample_count", "status", "updated_at"])
    return version
