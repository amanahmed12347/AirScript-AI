from django.core.management.utils import get_random_secret_key

from .base import *  # noqa: F403
from .base import env

DEBUG = True
LOCAL_PERSISTENCE_ENABLED = True
SECRET_KEY = env("DJANGO_SECRET_KEY", default="") or get_random_secret_key()
CHANNEL_LAYERS = {"default": {"BACKEND": "channels.layers.InMemoryChannelLayer"}}
