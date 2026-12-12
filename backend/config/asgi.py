import os

from channels.routing import ProtocolTypeRouter, URLRouter
from channels.security.websocket import OriginValidator
from django.conf import settings
from django.core.asgi import get_asgi_application
from django.urls import path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.production")
django_asgi = get_asgi_application()

from apps.core.consumers import SystemStatusConsumer  # noqa: E402

application = ProtocolTypeRouter({
    "http": django_asgi,
    "websocket": OriginValidator(
        URLRouter([path("ws/system/status/", SystemStatusConsumer.as_asgi())]),
        settings.WEBSOCKET_ALLOWED_ORIGINS,
    ),
})
