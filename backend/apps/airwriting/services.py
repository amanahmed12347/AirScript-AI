from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import WritingSession

Status = WritingSession.Status
TRANSITIONS = {
    Status.CREATED: {Status.ACTIVE, Status.CANCELLED},
    Status.ACTIVE: {Status.PAUSED, Status.COMPLETED, Status.CANCELLED},
    Status.PAUSED: {Status.ACTIVE, Status.COMPLETED, Status.CANCELLED},
}


@transaction.atomic
def transition_session(session_id, target):
    session = WritingSession.objects.select_for_update().get(pk=session_id)
    if target not in TRANSITIONS.get(session.status, ()):
        raise ValidationError("Writing session transition is not allowed.")
    now = timezone.now()
    if target == Status.ACTIVE and session.started_at is None:
        session.started_at = now
    if target in {Status.COMPLETED, Status.CANCELLED}:
        session.completed_at = now
    session.status = target
    session.save(update_fields=["status", "started_at", "completed_at", "updated_at"])
    return session
