import json
import os
import subprocess
import sys

import pytest
from channels.testing import WebsocketCommunicator
from django.conf import settings
from django.core.checks import run_checks
from django.db import OperationalError
from django.urls import reverse

from config.asgi import application


def test_django_check():
    assert run_checks() == []
    assert settings.USE_TZ and not settings.DEBUG
    assert settings.DATABASES["default"]["ENGINE"] == "django.db.backends.mysql"


def test_production_rejects_missing_secret():
    env = {
        **os.environ,
        "DJANGO_SECRET_KEY": "",
        "DJANGO_ALLOWED_HOSTS": "localhost",
        "DJANGO_WEBSOCKET_ORIGINS": "https://localhost",
        "MYSQL_PASSWORD": "synthetic-test-only",
    }
    result = subprocess.run(
        [sys.executable, "manage.py", "check", "--settings=config.settings.production"],
        env=env, capture_output=True, text=True, check=False,
    )
    assert result.returncode != 0
    assert "Production requires" in result.stderr


def test_liveness_needs_no_database(client):
    # pytest-django blocks database access in this test.
    response = client.get(reverse("v1:live"))
    assert response.json() == {"status": "available"}


def test_readiness_db_failure(client, monkeypatch):
    def unavailable():
        raise OperationalError("test private information")

    monkeypatch.setattr("apps.core.status.connection.cursor", unavailable)
    response = client.get(reverse("v1:ready"))
    assert response.status_code == 503
    assert response.json() == {"status": "unavailable"}


@pytest.mark.parametrize("kind,expected", [
    ("missing", "unavailable"), ("unset", "not_configured"),
    ("valid", "available"), ("invalid", "unavailable"),
])
def test_status_model_availability(client, settings, monkeypatch, tmp_path, kind, expected):
    model = tmp_path / "private-model.gguf"
    if kind in {"valid", "invalid"}:
        model.write_bytes(b"GGUF" if kind == "valid" else b"fake")
    settings.QWEN_MODEL_PATH = None if kind == "unset" else model
    monkeypatch.setattr("apps.core.status.mysql_status", lambda: "available")

    response = client.get(reverse("v1:status"))
    payload = response.json()
    assert payload["qwen_file"] == expected
    assert payload["qwen_inference"] == ("not_verified" if kind == "valid" else expected)
    assert payload["mysql"] == "available"
    assert payload["gesture"] == payload["cnn"] == payload["bilstm"] == "not_implemented"
    assert payload["ocr"] == "not_implemented"
    assert payload["online_ai"] == "not_configured"
    assert str(tmp_path) not in response.content.decode()
    assert "private-model" not in response.content.decode()
    assert "PASSWORD" not in response.content.decode()


def test_qwen_smoke_evidence_is_bound_to_current_file(client, settings, monkeypatch, tmp_path):
    model = tmp_path / "synthetic.gguf"
    model.write_bytes(b"GGUF")
    settings.QWEN_MODEL_PATH = model
    evidence = tmp_path / "evidence.json"
    settings.QWEN_SMOKE_EVIDENCE = evidence
    stat = model.stat()
    evidence.write_text(json.dumps({
        "model_file": {"name": model.name, "size": stat.st_size, "modified_ns": stat.st_mtime_ns},
        "output": "I AM LEARNING PYTHON",
    }), encoding="utf-8")
    monkeypatch.setattr("apps.core.status.mysql_status", lambda: "available")
    url = reverse("v1:status")
    response = client.get(url)
    assert response.json()["qwen_smoke"] == "available"
    assert response.json()["qwen_inference"] == "not_verified"
    model.write_bytes(b"GGUFchanged")
    assert client.get(url).json()["qwen_smoke"] == "not_verified"


def test_schema_and_local_swagger(client):
    response = client.get(reverse("schema"), HTTP_ACCEPT="application/vnd.oai.openapi+json")
    assert response.status_code == 200
    assert "/api/v1/health/live/" in response.json()["paths"]
    assert "503" in response.json()["paths"]["/api/v1/health/ready/"]["get"]["responses"]
    swagger = client.get(reverse("docs"))
    assert swagger.status_code == 200
    assert b"/static/drf_spectacular_sidecar/swagger-ui-dist/" in swagger.content


@pytest.mark.asyncio
async def test_websocket_status():
    socket = WebsocketCommunicator(
        application, "/ws/system/status/",
        headers=[(b"origin", b"http://127.0.0.1:5173")],
    )
    connected, _ = await socket.connect()
    assert connected
    assert await socket.receive_json_from() == {
        "type": "system.status", "backend": "available", "version": settings.VERSION,
    }
    assert (await socket.receive_output())["code"] == 1000
    await socket.disconnect()


@pytest.mark.asyncio
@pytest.mark.parametrize("origin", [b"https://invalid.example", b"http://127.0.0.1:9876", None])
async def test_websocket_rejects_origin(origin):
    socket = WebsocketCommunicator(
        application, "/ws/system/status/", headers=[(b"origin", origin)] if origin else [],
    )
    connected, _ = await socket.connect()
    assert not connected
    await socket.disconnect()
