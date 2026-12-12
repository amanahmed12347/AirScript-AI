from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerSplitView

from apps.core.views import Live, Ready, SystemStatus

api_urls = [
    path("health/live/", Live.as_view(), name="live"),
    path("health/ready/", Ready.as_view(), name="ready"),
    path("system/status/", SystemStatus.as_view(), name="status"),
]
urlpatterns = [
    path("api/v1/", include((api_urls, "core"), namespace="v1")),
    path("api/schema/", SpectacularAPIView.as_view(api_version="v1"), name="schema"),
    path("api/docs/", SpectacularSwaggerSplitView.as_view(url_name="schema"), name="docs"),
]
