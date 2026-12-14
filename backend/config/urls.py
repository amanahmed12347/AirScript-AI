from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerSplitView

from apps.airwriting.api import SessionDetail, SessionList
from apps.core.views import Live, Ready, SystemStatus
from apps.preferences.api import PreferenceDetail
from apps.vision.api import VisionCapabilities

api_urls = [
    path("vision/capabilities/", VisionCapabilities.as_view(), name="vision-capabilities"),
    path("sessions/", SessionList.as_view(), name="session-list"),
    path("sessions/<uuid:public_id>/", SessionDetail.as_view(), name="session-detail"),
    path("preferences/", PreferenceDetail.as_view(), name="preferences"),
    path("health/live/", Live.as_view(), name="live"),
    path("health/ready/", Ready.as_view(), name="ready"),
    path("system/status/", SystemStatus.as_view(), name="status"),
]
urlpatterns = [
    path("api/v1/", include((api_urls, "core"), namespace="v1")),
    path("api/schema/", SpectacularAPIView.as_view(api_version="v1"), name="schema"),
    path("api/docs/", SpectacularSwaggerSplitView.as_view(url_name="schema"), name="docs"),
]
