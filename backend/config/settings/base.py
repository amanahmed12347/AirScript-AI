import json
import logging
from pathlib import Path

import environ

ROOT = Path(__file__).resolve().parents[3]
env = environ.Env()
environ.Env.read_env(ROOT / ".env")

VERSION = "0.4.0"
PHASE = 4
DAPHNE_WEBSOCKET_MAX_MESSAGE_SIZE = 512 * 1024
DAPHNE_WEBSOCKET_MAX_FRAME_SIZE = DAPHNE_WEBSOCKET_MAX_MESSAGE_SIZE
DEBUG = False
LOCAL_PERSISTENCE_ENABLED = False
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=["127.0.0.1", "localhost"])
CORS_ALLOWED_ORIGINS = env.list("DJANGO_CORS_ORIGINS", default=[])
CSRF_TRUSTED_ORIGINS = env.list("DJANGO_CSRF_TRUSTED_ORIGINS", default=[])
WEBSOCKET_ALLOWED_ORIGINS = env.list("DJANGO_WEBSOCKET_ORIGINS", default=[
    "http://127.0.0.1:5173", "http://localhost:5173",
    "http://127.0.0.1:8000", "http://localhost:8000",
    "http://127.0.0.1:4173", "http://localhost:4173",
])
INSTALLED_APPS = [
    "apps.vision", "daphne", "django.contrib.auth", "django.contrib.contenttypes",
    "django.contrib.staticfiles", "corsheaders", "rest_framework",
    "drf_spectacular", "drf_spectacular_sidecar", "apps.core",
    "apps.airwriting",
    "apps.gestures",
    "apps.recognition",
    "apps.ocr",
    "apps.datasets",
    "apps.training",
    "apps.model_registry",
    "apps.ai_assistant",
    "apps.documents",
    "apps.preferences",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "APP_DIRS": True,
}]
TIME_ZONE = "UTC"
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
STATIC_URL = "/static/"
STATIC_ROOT = ROOT / "staticfiles"
MEDIA_ROOT = ROOT / "storage"
STORAGES = {
    "default": {"BACKEND": "apps.core.storage.PrivateStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}
DATABASES = {"default": {
    "ENGINE": "django.db.backends.mysql",
    "HOST": env("MYSQL_HOST", default="127.0.0.1"),
    "PORT": env.int("MYSQL_PORT", default=3306),
    "NAME": env("MYSQL_DATABASE", default="airscript_ai"),
    "USER": env("MYSQL_USER", default="airscript_app"),
    "PASSWORD": env("MYSQL_PASSWORD", default=""),
    "TEST": {"NAME": env("MYSQL_TEST_DATABASE", default="airscript_test")},
    "OPTIONS": {
        "charset": "utf8mb4", "connect_timeout": 2, "read_timeout": 2, "write_timeout": 2,
        "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
    },
}}
REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_VERSIONING_CLASS": "rest_framework.versioning.NamespaceVersioning",
    "ALLOWED_VERSIONS": ["v1"],
    "DEFAULT_VERSION": "v1",
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "UNAUTHENTICATED_USER": None,
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
}
SPECTACULAR_SETTINGS = {
    "TITLE": "AirScript AI API", "VERSION": VERSION,
    "SERVE_INCLUDE_SCHEMA": False,
    "ENUM_NAME_OVERRIDES": {"ServiceState": "apps.core.views.STATUS_VALUES"},
    "SWAGGER_UI_DIST": "SIDECAR", "SWAGGER_UI_FAVICON_HREF": "SIDECAR",
}
qwen_path = env("QWEN_MODEL_PATH", default="").strip()
QWEN_MODEL_PATH = ROOT / qwen_path if qwen_path else None
smoke_path = env("QWEN_SMOKE_EVIDENCE", default="").strip()
QWEN_SMOKE_EVIDENCE = ROOT / smoke_path if smoke_path else None
QWEN_MODEL_NAME = env("QWEN_MODEL_NAME", default="qwen2.5-1.5b-instruct")
QWEN_CONTEXT_SIZE = env.int("QWEN_CONTEXT_SIZE", default=2048)
QWEN_MAX_TOKENS = env.int("QWEN_MAX_TOKENS", default=256)
QWEN_TEMPERATURE = env.float("QWEN_TEMPERATURE", default=0.1)
QWEN_THREADS = env.int("QWEN_THREADS", default=0) or None
QWEN_GPU_LAYERS = env.int("QWEN_GPU_LAYERS", default=0)
AI_PROVIDER_MODE = env("AI_PROVIDER_MODE", default="offline-only")

HAND_TRACKING_ENABLED = env.bool("HAND_TRACKING_ENABLED", default=True)
HAND_TRACKING_RESET_GAP_SECONDS = env.float("HAND_TRACKING_RESET_GAP_SECONDS", default=2.0)
HAND_TRACKING_LOST_SECONDS = env.float("HAND_TRACKING_LOST_SECONDS", default=0.75)
HAND_TRACKING_MAX_HANDS = env.int("HAND_TRACKING_MAX_HANDS", default=1)
HAND_MIN_DETECTION_CONFIDENCE = env.float("HAND_MIN_DETECTION_CONFIDENCE", default=0.5)
HAND_MIN_PRESENCE_CONFIDENCE = env.float("HAND_MIN_PRESENCE_CONFIDENCE", default=0.5)
HAND_MIN_TRACKING_CONFIDENCE = env.float("HAND_MIN_TRACKING_CONFIDENCE", default=0.5)
mediapipe_path = env("MEDIAPIPE_MODEL_PATH", default="").strip()
MEDIAPIPE_MODEL_PATH = (
    ROOT / mediapipe_path
    if mediapipe_path
    else ROOT / "model_weights/mediapipe/hand_landmarker.task"
)


class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "time": self.formatTime(record),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        })


LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"json": {"()": "config.settings.base.JsonFormatter"}},
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "json"}},
    "loggers": {"apps.core": {"handlers": ["console"], "level": "INFO", "propagate": False}},
}
