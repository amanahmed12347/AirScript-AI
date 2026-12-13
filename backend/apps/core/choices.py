from django.db import models


class Provider(models.TextChoices):
    QWEN = "local_qwen"
    DICTIONARY = "local_dictionary"
    OPENROUTER = "openrouter"
    GEMINI = "gemini"

    @classmethod
    def online(cls):
        return {cls.OPENROUTER, cls.GEMINI}


class AIMode(models.TextChoices):
    AUTOMATIC = "automatic"
    ONLINE_ONLY = "online_only"
    OFFLINE_ONLY = "offline_only"
