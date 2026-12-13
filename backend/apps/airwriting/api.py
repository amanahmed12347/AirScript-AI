from drf_spectacular.utils import extend_schema
from rest_framework import mixins
from rest_framework.pagination import PageNumberPagination

from apps.core.models import Workspace
from apps.core.persistence import StrictModelSerializer, WorkspaceAPIView

from .models import WritingSession


class SessionSerializer(StrictModelSerializer):
    class Meta:
        model = WritingSession
        fields = (
            "public_id",
            "title",
            "status",
            "created_at",
            "updated_at",
            "started_at",
            "completed_at",
        )
        read_only_fields = tuple(field for field in fields if field != "title")


class SessionPagination(PageNumberPagination):
    page_size = 20


class SessionView(WorkspaceAPIView):
    serializer_class = SessionSerializer
    queryset = WritingSession.objects.filter(workspace__slug=Workspace.LOCAL).order_by(
        "-created_at", "-pk"
    )


class SessionList(mixins.ListModelMixin, mixins.CreateModelMixin, SessionView):
    pagination_class = SessionPagination

    def get(self, request, *args, **kwargs):
        return self.list(request, *args, **kwargs)

    @extend_schema(
        description="Create metadata only. Send a same-origin CSRF token from a prior GET."
    )
    def post(self, request, *args, **kwargs):
        return self.create(request, *args, **kwargs)

    def perform_create(self, serializer):
        serializer.save(workspace=Workspace.objects.get(slug=Workspace.LOCAL))


class SessionDetail(mixins.RetrieveModelMixin, SessionView):
    lookup_field = "public_id"

    def get(self, request, *args, **kwargs):
        return self.retrieve(request, *args, **kwargs)
