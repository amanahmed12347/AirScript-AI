from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import TrainingJob

Status = TrainingJob.Status
TRANSITIONS = {
    Status.QUEUED: {Status.RUNNING, Status.CANCELLED},
    Status.RUNNING: {Status.COMPLETED, Status.FAILED, Status.CANCELLED},
}


@transaction.atomic
def transition_training_job(job_id, target, *, error_summary=""):
    job = TrainingJob.objects.select_for_update().get(pk=job_id)
    if target not in TRANSITIONS.get(job.status, ()):
        raise ValidationError("Training job transition is not allowed.")
    if error_summary and target != Status.FAILED:
        raise ValidationError("An error summary is only accepted for failed jobs.")
    now = timezone.now()
    if target == Status.RUNNING:
        job.started_at = now
    else:
        job.completed_at = now
    if target == Status.COMPLETED:
        job.current_epoch = job.total_epochs
        job.progress = 100
    job.status = target
    job.error_summary = error_summary
    job.save(
        update_fields=[
            "status",
            "started_at",
            "completed_at",
            "current_epoch",
            "progress",
            "error_summary",
            "updated_at",
        ]
    )
    return job
