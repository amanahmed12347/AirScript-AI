import json
from uuid import uuid4

import pytest
from django.db import OperationalError
from django.test import Client

from apps.airwriting.models import WritingSession
from apps.core.models import Workspace

pytestmark = pytest.mark.django_db
ORIGIN = "http://127.0.0.1:8000"
SESSIONS = "/api/v1/sessions/"
PREFERENCES = "/api/v1/preferences/"


@pytest.fixture
def local():
    return Client(enforce_csrf_checks=True, HTTP_HOST="127.0.0.1:8000")


def csrf(local, url=SESSIONS):
    assert local.get(url).status_code == 200
    return {"HTTP_ORIGIN": ORIGIN, "HTTP_X_CSRFTOKEN": local.cookies["csrftoken"].value}


def test_post_get_and_detail_use_public_ids_only(local):
    headers = csrf(local)
    response = local.post(SESSIONS, {"title": "東京 🖊"}, content_type="application/json", **headers)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "東京 🖊" and data["status"] == "created"
    assert local.get(SESSIONS + data["public_id"] + "/").json() == data
    assert local.get(SESSIONS + str(uuid4()) + "/").status_code == 404
    assert local.get(SESSIONS).json()["results"] == [data]
    assert {"id", "workspace", "raw_text", "final_text", "drawing_asset"}.isdisjoint(data)
    assert response["Cache-Control"] == "no-store"


def test_pagination_uses_two_selects(local, django_assert_num_queries):
    workspace = Workspace.objects.get(slug="local")
    for index in range(25):
        WritingSession.objects.create(workspace=workspace, title=f"Session {index}")
    with django_assert_num_queries(2):
        first = local.get(SESSIONS).json()
    second = local.get(f"{SESSIONS}?page=2").json()
    assert len(first["results"]) == 20 and len(second["results"]) == 5
    assert first["count"] == second["count"] == 25
    assert first["results"][0]["title"] == "Session 24"
    assert not {row["public_id"] for row in first["results"]} & {
        row["public_id"] for row in second["results"]
    }


@pytest.mark.parametrize(
    "body", [{}, {"title": " "}, {"title": "a" * 161}, {"title": "okay", "status": "completed"}]
)
def test_post_validation(local, body):
    assert (
        local.post(SESSIONS, body, content_type="application/json", **csrf(local)).status_code
        == 400
    )
    assert not WritingSession.objects.exists()


def test_roundtrip_preferences_and_partial_validation(local):
    headers = csrf(local, PREFERENCES)
    initial = local.get(PREFERENCES).json()
    assert initial["preferred_hand"] == "right" and initial["ai_mode"] == "offline_only"
    updated = local.patch(
        PREFERENCES,
        {"preferred_hand": "left", "drawing_thickness": 7},
        content_type="application/json",
        **headers,
    )
    assert updated.status_code == 200
    assert updated.json() == local.get(PREFERENCES).json()
    assert updated.json()["preferred_hand"] == "left"
    for invalid in [
        {"drawing_thickness": 25},
        {"ai_mode": "online_only"},
        {"selected_provider": "gemini"},
    ]:
        rejected = local.patch(PREFERENCES, invalid, content_type="application/json", **headers)
        assert rejected.status_code == 400
    assert local.get(PREFERENCES).json()["drawing_thickness"] == 7


def test_access_requires_loopback_same_origin_and_csrf(local, settings):
    headers = csrf(local)
    assert (
        local.post(
            SESSIONS, {"title": "blocked"}, content_type="application/json", HTTP_ORIGIN=ORIGIN
        ).status_code
        == 403
    )
    assert (
        local.post(
            SESSIONS,
            {"title": "blocked"},
            content_type="application/json",
            HTTP_X_CSRFTOKEN=headers["HTTP_X_CSRFTOKEN"],
        ).status_code
        == 403
    )
    for check in [
        {"HTTP_ORIGIN": "https://other.example"},
        {"REMOTE_ADDR": "192.0.2.1"},
        {"HTTP_SEC_FETCH_SITE": "cross-site"},
    ]:
        assert local.get(PREFERENCES, **check).status_code == 403
        assert (
            local.post(
                SESSIONS, {"title": "blocked"}, content_type="application/json", **(headers | check)
            ).status_code
            == 403
        )
    settings.LOCAL_PERSISTENCE_ENABLED = False
    assert local.get(PREFERENCES).status_code == 403
    assert local.get("/api/v1/health/live/").status_code == 200


def test_payload_bound_and_method_surface(local):
    denied = local.post(
        SESSIONS,
        json.dumps({"title": "a" * 17_000}),
        content_type="application/json",
        **csrf(local),
    )
    assert denied.status_code == 413
    assert local.get("/api/v1/models/").status_code == 404
    assert local.delete(SESSIONS, **csrf(local)).status_code == 405


def test_database_error_is_sanitized(local, monkeypatch):
    def fail(*args, **kwargs):
        raise OperationalError("sensitive driver message and private path")

    monkeypatch.setattr("apps.airwriting.api.SessionList.get_queryset", fail)
    response = local.get(SESSIONS)
    assert response.status_code == 503
    assert response.json() == {"detail": "Workspace storage is unavailable."}
    assert local.get("/api/v1/health/live/").status_code == 200


def test_schema_includes_only_implemented_workspace_routes(local):
    response = local.get("/api/schema/", HTTP_ACCEPT="application/vnd.oai.openapi+json")
    paths = response.json()["paths"]
    assert set(paths[SESSIONS]) == {"get", "post"}
    assert set(paths[SESSIONS + "{public_id}/"]) == {"get"}
    assert set(paths[PREFERENCES]) == {"get", "patch"}
    assert "/api/v1/training/" not in paths
