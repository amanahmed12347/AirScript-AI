import logging
from io import BytesIO
from urllib.parse import urlsplit

from django.conf import settings
from django.core.exceptions import ObjectDoesNotExist
from django.db import InterfaceError, OperationalError, ProgrammingError
from django.middleware.csrf import get_token
from rest_framework import serializers
from rest_framework.authentication import SessionAuthentication
from rest_framework.exceptions import APIException, PermissionDenied
from rest_framework.generics import GenericAPIView
from rest_framework.parsers import JSONParser
from rest_framework.permissions import SAFE_METHODS, BasePermission

logger = logging.getLogger(__name__)


class WorkspaceUnavailable(APIException):
    status_code = 503
    default_detail = "Workspace storage is unavailable."


class PayloadTooLarge(APIException):
    status_code = 413
    default_detail = "Request exceeds the 16 KiB workspace limit."


class SmallJSONParser(JSONParser):
    def parse(self, stream, media_type=None, parser_context=None):
        limit = 16 * 1024
        payload = stream.read(limit + 1)
        if len(payload) > limit:
            raise PayloadTooLarge()
        return super().parse(BytesIO(payload), media_type, parser_context)


class LocalWorkspacePermission(BasePermission):
    def has_permission(self, request, view):
        if not settings.LOCAL_PERSISTENCE_ENABLED:
            return False
        if request.META.get("REMOTE_ADDR") not in {"127.0.0.1", "::1", "::ffff:127.0.0.1"}:
            return False
        if urlsplit(f"//{request.get_host()}").hostname not in {"localhost", "127.0.0.1", "::1"}:
            return False
        origin = request.headers.get("Origin")
        own_origin = f"{request.scheme}://{request.get_host()}"
        if origin is not None and origin != own_origin:
            return False
        if request.headers.get("Sec-Fetch-Site") in {"cross-site", "same-site"}:
            return False
        if request.method not in SAFE_METHODS:
            if origin != own_origin:
                return False
            try:
                SessionAuthentication().enforce_csrf(request)
            except PermissionDenied:
                raise PermissionDenied("CSRF verification failed.") from None
        return True


class WorkspaceAPIView(GenericAPIView):
    permission_classes = [LocalWorkspacePermission]
    parser_classes = [SmallJSONParser]

    def handle_exception(self, exc):
        if isinstance(
            exc, (OperationalError, InterfaceError, ProgrammingError, ObjectDoesNotExist)
        ):
            logger.warning("Workspace database unavailable (%s)", type(exc).__name__)
            exc = WorkspaceUnavailable()
        return super().handle_exception(exc)

    def finalize_response(self, request, response, *args, **kwargs):
        if request.method == "GET" and response.status_code == 200:
            get_token(request)
        response = super().finalize_response(request, response, *args, **kwargs)
        response["Cache-Control"] = "no-store"
        return response


class StrictModelSerializer(serializers.ModelSerializer):
    def to_internal_value(self, data):
        if isinstance(data, dict):
            unexpected = data.keys() - {
                key for key, field in self.fields.items() if not field.read_only
            }
            if unexpected:
                raise serializers.ValidationError(
                    {key: ["This field is not writable."] for key in sorted(unexpected)}
                )
        return super().to_internal_value(data)
