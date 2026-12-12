import pytest
from django.contrib.auth.models import Group
from django.db import connection, transaction
from django.urls import reverse

pytestmark = pytest.mark.django_db


def test_live_mysql_readiness(client):
    assert connection.vendor == "mysql"
    response = client.get(reverse("v1:ready"))
    assert response.status_code == 200
    assert response.json() == {"status": "available"}


def test_unicode_storage_and_engine():
    label = "Verification नमस्ते 字 ✍️ 🖊"
    key = Group.objects.create(name=label).pk
    assert Group.objects.get(pk=key).name == label
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT ENGINE, TABLE_COLLATION FROM information_schema.tables "
            "WHERE table_schema = DATABASE() AND table_name = %s", [Group._meta.db_table]
        )
        engine, collation = cursor.fetchone()
    assert engine == "InnoDB"
    assert collation.startswith("utf8mb4_")


def test_transaction_rollback():
    class AbortWrite(Exception):
        pass

    with pytest.raises(AbortWrite), transaction.atomic():
        Group.objects.create(name="Synthetic rollback check")
        raise AbortWrite

    assert not Group.objects.filter(name="Synthetic rollback check").exists()
