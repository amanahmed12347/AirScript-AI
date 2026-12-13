from django.db import migrations


def seed_local_workspace(apps, schema_editor):
    alias = schema_editor.connection.alias
    Workspace = apps.get_model("core", "Workspace")
    UserPreference = apps.get_model("preferences", "UserPreference")
    ModelVersion = apps.get_model("model_registry", "ModelVersion")
    workspace, _ = Workspace.objects.using(alias).get_or_create(slug="local")
    UserPreference.objects.using(alias).get_or_create(workspace=workspace)
    ModelVersion.objects.using(alias).get_or_create(
        workspace=workspace,
        name="qwen2.5-1.5b-instruct",
        version="q4_k_m",
        defaults={
            "model_type": "language_model",
            "architecture": "qwen2",
            "framework": "llama-cpp-python",
            "artifact_format": "gguf",
            "artifact_label": "qwen2.5-1.5b-instruct-q4_k_m.gguf",
            "artifact_sha256": "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e",
            "artifact_bytes": 1_117_320_736,
            "quantization": "Q4_K_M",
            "metadata_verified": True,
            "inference_tested": True,
            "runtime_config": {
                "context_size": 2048,
                "max_tokens": 256,
                "temperature": 0.1,
                "threads": 2,
                "gpu_layers": 0,
            },
        },
    )


class Migration(migrations.Migration):
    dependencies = [("model_registry", "0001_initial"), ("preferences", "0001_initial")]

    # Reversing this data operation must not delete a workspace that now holds user data.
    operations = [migrations.RunPython(seed_local_workspace, migrations.RunPython.noop)]
