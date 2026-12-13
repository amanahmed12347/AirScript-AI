from django.core.exceptions import ValidationError
from django.db.models.signals import pre_delete
from django.dispatch import receiver

from .models import DatasetVersion, DatasetVersionSample


@receiver(pre_delete, sender=DatasetVersion)
def protect_published_version(sender, instance, **kwargs):
    if instance.status == DatasetVersion.Status.PUBLISHED:
        raise ValidationError("Published snapshots are retained.")


@receiver(pre_delete, sender=DatasetVersionSample)
def protect_published_membership(sender, instance, using, **kwargs):
    if (
        DatasetVersion.objects.using(using)
        .filter(pk=instance.version_id, status=DatasetVersion.Status.PUBLISHED)
        .exists()
    ):
        raise ValidationError("Published snapshot membership is retained.")
