from django.core.exceptions import ImproperlyConfigured

from .development import *  # noqa: F403
from .development import DATABASES, env

DEBUG = False
test_name = DATABASES["default"]["TEST"]["NAME"]
if test_name == DATABASES["default"]["NAME"]:
    raise ImproperlyConfigured("The test schema must be separate from the application schema.")
DATABASES = {"default": {
    **DATABASES["default"],
    "USER": env("MYSQL_TEST_USER", default="airscript_test"),
    "PASSWORD": env("MYSQL_TEST_PASSWORD", default=""),
}}
