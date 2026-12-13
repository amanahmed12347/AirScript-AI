from django.db import transaction
from drf_spectacular.utils import extend_schema
from rest_framework.response import Response

from apps.core.models import Workspace
from apps.core.persistence import StrictModelSerializer, WorkspaceAPIView

from .models import UserPreference


class PreferenceSerializer(StrictModelSerializer):
    class Meta:
        model = UserPreference
        fields = (
            "theme",
            "preferred_hand",
            "camera_preference",
            "drawing_thickness",
            "recognition_mode",
            "ai_mode",
            "selected_provider",
            "text_correction",
            "retention_days",
            "updated_at",
        )
        read_only_fields = ("ai_mode", "selected_provider", "updated_at")


class PreferenceDetail(WorkspaceAPIView):
    serializer_class = PreferenceSerializer
    queryset = UserPreference.objects.filter(workspace__slug=Workspace.LOCAL)

    def get(self, request):
        return Response(self.get_serializer(self.get_queryset().get()).data)

    @extend_schema(description="Update non-sensitive preferences with a same-origin CSRF token.")
    @transaction.atomic
    def patch(self, request):
        preference = self.get_queryset().select_for_update().get()
        serializer = self.get_serializer(preference, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
