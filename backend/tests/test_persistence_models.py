from decimal import Decimal

import pytest
from django.core.exceptions import SuspiciousFileOperation, ValidationError
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.db import IntegrityError, connection, transaction
from django.db.models import ProtectedError
from django.utils import timezone

from apps.ai_assistant.models import AICorrection
from apps.airwriting.models import Stroke, WritingSession
from apps.airwriting.services import transition_session
from apps.core.models import StoredAsset, Workspace
from apps.datasets.models import Dataset, DatasetSample, DatasetVersion
from apps.datasets.services import publish_version
from apps.documents.models import Document
from apps.gestures.models import GestureEvent
from apps.model_registry.models import ModelVersion
from apps.ocr.models import OCRResult
from apps.preferences.models import UserPreference
from apps.recognition.models import RecognitionResult
from apps.training.models import ModelType, TrainingJob, TrainingMetric
from apps.training.services import transition_training_job

pytestmark = pytest.mark.django_db
DIGEST = "a" * 64


@pytest.fixture
def workspace():
    return Workspace.objects.get(slug="local")


@pytest.fixture
def writing_session(workspace):
    return WritingSession.objects.create(workspace=workspace, title="नमस्ते 🖊")


@pytest.fixture
def asset(workspace):
    def make(category=StoredAsset.Category.DRAWING, **overrides):
        data = dict(
            workspace=workspace,
            category=category,
            media_type="application/octet-stream",
            sha256=DIGEST,
            byte_size=64,
        )
        return StoredAsset.objects.create(**(data | overrides))

    return make


@pytest.fixture
def dataset(workspace):
    return Dataset.objects.create(
        workspace=workspace, name="Synthetic", kind=Dataset.Kind.CHARACTER
    )


def sample(dataset, label="字", **overrides):
    data = dict(
        dataset=dataset,
        label=label,
        origin=DatasetSample.Origin.SYNTHETIC,
        quality=DatasetSample.Quality.APPROVED,
    )
    return DatasetSample.objects.create(**(data | overrides))


@pytest.fixture
def published(dataset, asset):
    row = sample(dataset)
    return publish_version(dataset.pk, 1, asset(StoredAsset.Category.MANIFEST), {row.pk: "train"})


def test_session_state_machine_and_unicode(writing_session):
    assert WritingSession.objects.get(pk=writing_session.pk).title == "नमस्ते 🖊"
    with pytest.raises(ValidationError):
        transition_session(writing_session.pk, WritingSession.Status.COMPLETED)
    active = transition_session(writing_session.pk, WritingSession.Status.ACTIVE)
    assert timezone.is_aware(active.started_at)
    transition_session(writing_session.pk, WritingSession.Status.PAUSED)
    resumed = transition_session(writing_session.pk, WritingSession.Status.ACTIVE)
    assert resumed.started_at == active.started_at
    completed = transition_session(writing_session.pk, WritingSession.Status.COMPLETED)
    assert completed.completed_at >= active.started_at
    with pytest.raises(ValidationError):
        transition_session(writing_session.pk, WritingSession.Status.ACTIVE)


def test_required_fields_and_database_constraints(workspace, writing_session):
    with pytest.raises(ValidationError, match="blank"):
        WritingSession.objects.create(workspace=workspace, title="")
    with pytest.raises(IntegrityError), transaction.atomic():
        WritingSession.objects.filter(pk=writing_session.pk).update(status="active")
    with pytest.raises(IntegrityError), transaction.atomic():
        WritingSession.objects.filter(pk=writing_session.pk).update(workspace_id=9_876_543)
    writing_session.refresh_from_db()
    assert writing_session.status == "created"
    with pytest.raises(IntegrityError), transaction.atomic():
        Workspace.objects.create(slug="local")


def test_strokes_are_ordered_and_unique(writing_session):
    point = [{"x": 0.4, "y": 1, "t_ms": 0, "z": -0.4, "confidence": 0.8}]
    for sequence in (2, 1):
        Stroke.objects.create(
            session=writing_session,
            sequence=sequence,
            points=point,
            start_ms=sequence * 10,
            duration_ms=0,
            point_count=1,
        )
    assert list(writing_session.strokes.values_list("sequence", flat=True)) == [1, 2]
    with pytest.raises(IntegrityError), transaction.atomic():
        Stroke.objects.create(
            session=writing_session,
            sequence=1,
            points=point,
            start_ms=0,
            duration_ms=0,
            point_count=1,
        )


@pytest.mark.parametrize(
    "points,duration,count",
    [
        ([{"x": float("nan"), "y": 0, "t_ms": 0}], 0, 1),
        ([{"x": 1.1, "y": 0, "t_ms": 0}], 0, 1),
        ([{"x": 0, "y": 0, "t_ms": True}], 1, 1),
        (
            [{"x": 0, "y": 0, "t_ms": 0}, {"x": 0, "y": 0, "t_ms": 2}, {"x": 0, "y": 0, "t_ms": 1}],
            1,
            3,
        ),
        ([{"x": 0, "y": 0, "t_ms": 0}], 2, 1),
        ([{"x": 0, "y": 0, "t_ms": 0}], 0, 2),
        ([{"x": 0, "y": 0, "t_ms": 0}] * 2049, 0, 2049),
    ],
)
def test_trajectory_validation(writing_session, points, duration, count):
    with pytest.raises(ValidationError):
        Stroke.objects.create(
            session=writing_session,
            sequence=1,
            start_ms=0,
            duration_ms=duration,
            points=points,
            point_count=count,
        )


def test_asset_metadata_and_private_storage(asset, settings, tmp_path, writing_session):
    settings.MEDIA_ROOT = tmp_path
    drawing = asset(original_name="sketch.png")
    assert drawing.storage_key == f"assets/{drawing.public_id.hex}"
    assert (
        default_storage.save(drawing.storage_key, ContentFile(b"synthetic")) == drawing.storage_key
    )
    with default_storage.open(drawing.storage_key) as content:
        assert content.read() == b"synthetic"
    with pytest.raises(ValueError, match="no public URL"):
        default_storage.url(drawing.storage_key)
    with pytest.raises(SuspiciousFileOperation):
        default_storage.open("../escape")
    with pytest.raises(ValidationError):
        asset(storage_key="C:/outside")
    with pytest.raises(ValidationError):
        asset(original_name="..\\outside.png")
    with pytest.raises(ValidationError):
        asset(byte_size=0)
    with pytest.raises(ValidationError):
        asset(sha256="invalid")
    writing_session.drawing_asset = drawing
    writing_session.save()
    with pytest.raises(ProtectedError):
        drawing.delete()
    assert default_storage.exists(drawing.storage_key)


def test_ocr_and_document_survive_session_deletion(asset, writing_session, workspace):
    image = asset(StoredAsset.Category.OCR_INPUT)
    result = OCRResult.objects.create(
        image=image,
        session=writing_session,
        engine="tesseract",
        extracted_text="नमस्ते",
        boxes=[{"x": 0.1, "y": 0.1, "width": 0.4, "height": 0.2}],
    )
    doc = Document.objects.create(
        workspace=workspace, session=writing_session, title="Save", content="文字"
    )
    event = GestureEvent.objects.create(
        session=writing_session, label="space", relative_ms=5, confidence=".7"
    )
    assert event.confidence == Decimal("0.7")
    writing_session.delete()
    assert not GestureEvent.objects.filter(pk=event.pk).exists()
    result.refresh_from_db()
    doc.refresh_from_db()
    assert result.session_id is None and doc.session_id is None and doc.content == "文字"
    with pytest.raises(ProtectedError):
        image.delete()
    with pytest.raises(ValidationError):
        OCRResult.objects.create(image=asset(), engine="tesseract")


def test_snapshot_freezes_label_and_protects_provenance(dataset, published):
    membership = published.memberships.get()
    original = membership.sample
    original.label = "edited"
    original.save()
    membership.refresh_from_db()
    assert membership.label == "字" and membership.split == "train"
    membership.label = "tamper"
    with pytest.raises(ValidationError):
        membership.save()
    with pytest.raises(ValidationError), transaction.atomic():
        published.memberships.all().delete()
    published.sample_count += 1
    with pytest.raises(ValidationError):
        published.save()
    with pytest.raises(ProtectedError):
        original.delete()
    with pytest.raises(ProtectedError):
        dataset.delete()


@pytest.mark.parametrize("group", ["writer_key", "recording_key", "augmentation"])
def test_publish_split_guards_and_rollback(dataset, asset, group):
    shared = {} if group == "augmentation" else {group: "same-origin"}
    one = sample(dataset, **shared)
    two = sample(
        dataset,
        "A",
        **shared,
        **({"origin": "augmented", "source": one} if group == "augmentation" else {}),
    )
    manifest = asset(StoredAsset.Category.MANIFEST)
    with pytest.raises(ValidationError):
        publish_version(dataset.pk, 1, manifest, {one.pk: "train", two.pk: "test"})
    assert not DatasetVersion.objects.filter(dataset=dataset, number=1).exists()


def test_snapshot_rejects_unreviewed_foreign_and_unconsented_samples(dataset, asset, workspace):
    other = Dataset.objects.create(workspace=workspace, name="Other", kind=Dataset.Kind.CHARACTER)
    elsewhere = sample(other)
    pending = sample(dataset, quality="pending")
    manifest = asset(StoredAsset.Category.MANIFEST)
    with pytest.raises(ValidationError):
        sample(dataset, origin="user_collected")
    with pytest.raises(ValidationError):
        sample(dataset, origin="augmented", source=elsewhere)
    for row in [elsewhere, pending]:
        with pytest.raises(ValidationError):
            publish_version(dataset.pk, 1, manifest, {row.pk: "train"})


def test_training_lifecycle_metrics_and_model_provenance(published, workspace, asset):
    job = TrainingJob.objects.create(
        dataset_version=published, total_epochs=3, model_type=ModelType.CNN
    )
    with pytest.raises(ValidationError):
        transition_training_job(job.pk, TrainingJob.Status.COMPLETED)
    with pytest.raises(IntegrityError), transaction.atomic():
        TrainingJob.objects.filter(pk=job.pk).update(progress=101)
    transition_training_job(job.pk, TrainingJob.Status.RUNNING)
    metric = TrainingMetric.objects.create(
        job=job, step=1, name="loss", value="0.25", split="train"
    )
    assert metric.value == Decimal("0.25")
    with pytest.raises(ValidationError):
        TrainingMetric.objects.create(job=job, step=2, name="loss", value="Infinity", split="train")
    with pytest.raises(IntegrityError), transaction.atomic():
        TrainingMetric.objects.create(job=job, step=1, name="loss", value="0.5", split="train")
    completed = transition_training_job(job.pk, TrainingJob.Status.COMPLETED)
    assert (completed.progress, completed.current_epoch) == (100, 3)
    checkpoint = asset(StoredAsset.Category.CHECKPOINT)
    props = dict(
        workspace=workspace,
        name="Synthetic",
        version="1",
        model_type=ModelType.CNN,
        architecture="cnn",
        framework="test",
        artifact_format="pytorch",
        artifact=checkpoint,
        artifact_bytes=64,
        artifact_sha256=DIGEST,
        trained=True,
        training_job=job,
        dataset_version=published,
    )
    with pytest.raises(ValidationError):
        ModelVersion.objects.create(**(props | {"artifact_sha256": "b" * 64}))
    model = ModelVersion.objects.create(**props)
    assert job.output == model
    with pytest.raises(ProtectedError):
        job.delete()
    with pytest.raises(ProtectedError):
        checkpoint.delete()
    with pytest.raises(ProtectedError):
        published.delete()


def test_qwen_seed_does_not_claim_integration(workspace):
    qwen = ModelVersion.objects.get(workspace=workspace, name="qwen2.5-1.5b-instruct")
    assert qwen.metadata_verified and qwen.inference_tested
    assert not qwen.integrated and qwen.status == "registered"
    assert qwen.artifact_id is None and not qwen.trained
    assert (
        qwen.artifact_sha256 == "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e"
    )
    assert qwen.runtime_config["gpu_layers"] == 0


def test_correction_preserves_recognition_and_requires_consent(writing_session):
    prediction = RecognitionResult.objects.create(
        session=writing_session, kind="word", engine="cnn", predicted_text="Helo", confidence=None
    )
    with pytest.raises(ValidationError):
        AICorrection.objects.create(
            recognition_result=prediction,
            original_text="Helo",
            suggested_text="Hello",
            provider="openrouter",
            mode="automatic",
        )
    correction = AICorrection.objects.create(
        recognition_result=prediction,
        original_text="Helo",
        suggested_text="Hello",
        provider="local_dictionary",
    )
    correction.status = "accepted"
    correction.accepted_text = "Hello"
    correction.save()
    assert RecognitionResult.objects.get(pk=prediction.pk).predicted_text == "Helo"
    correction.original_text = "Hello"
    with pytest.raises(ValidationError):
        correction.save()
    prediction.predicted_text = "Hello"
    with pytest.raises(ValidationError):
        prediction.save()
    with pytest.raises(ProtectedError):
        writing_session.delete()


def test_preferences_bounds_and_mysql_table_metadata(workspace):
    preference = UserPreference.objects.get(workspace=workspace)
    assert preference.ai_mode == "offline_only"
    with pytest.raises(IntegrityError), transaction.atomic():
        UserPreference.objects.filter(pk=preference.pk).update(drawing_thickness=30)
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT ENGINE, TABLE_COLLATION FROM information_schema.TABLES "
            "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = %s",
            [Stroke._meta.db_table],
        )
        engine, collation = cursor.fetchone()
    assert connection.vendor == "mysql" and engine == "InnoDB" and collation.startswith("utf8mb4_")


def test_empty_json_values_keep_their_declared_shape(writing_session, published, workspace, asset):
    with pytest.raises(ValidationError, match="candidates"):
        RecognitionResult.objects.create(
            session=writing_session,
            kind="word",
            engine="cnn",
            candidates={},
        )
    with pytest.raises(ValidationError, match="boxes"):
        OCRResult.objects.create(
            image=asset(StoredAsset.Category.OCR_INPUT), engine="tesseract", boxes={}
        )
    with pytest.raises(ValidationError, match="configuration"):
        TrainingJob.objects.create(
            dataset_version=published,
            model_type=ModelType.CNN,
            total_epochs=1,
            configuration=[],
        )
    with pytest.raises(ValidationError, match="JSON objects"):
        ModelVersion.objects.create(
            workspace=workspace,
            name="Synthetic",
            version="1",
            model_type=ModelType.CNN,
            architecture="cnn",
            framework="test",
            artifact_format="pytorch",
            evaluation=[],
        )
