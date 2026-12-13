from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q

from apps.core.models import Record, require_same_workspace, text_field


class Document(Record):
    workspace = models.ForeignKey("core.Workspace", on_delete=models.PROTECT)
    session = models.ForeignKey(
        "airwriting.WritingSession",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    title = models.CharField(max_length=160)
    content = text_field()
    original_text = text_field()
    revision = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])

    class Meta:
        indexes = [
            models.Index(fields=["workspace", "-updated_at"], name="document_workspace_updated")
        ]
        constraints = [
            models.CheckConstraint(condition=Q(revision__gte=1), name="document_revision_positive")
        ]

    def clean(self):
        if self.session_id:
            require_same_workspace(self.workspace_id, self.session.workspace_id, "session")
        self.protect_fields("workspace_id", "original_text")
