from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F403
from .base import env

SECRET_KEY = env("DJANGO_SECRET_KEY")
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS")
WEBSOCKET_ALLOWED_ORIGINS = env.list("DJANGO_WEBSOCKET_ORIGINS")
if (len(SECRET_KEY) < 50 or len(set(SECRET_KEY)) < 5 or not ALLOWED_HOSTS
        or "*" in ALLOWED_HOSTS or not WEBSOCKET_ALLOWED_ORIGINS
        or "*" in WEBSOCKET_ALLOWED_ORIGINS or not env("MYSQL_PASSWORD")):
    raise ImproperlyConfigured("Production requires a strong secret, database password and explicit origins/hosts.")

SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
