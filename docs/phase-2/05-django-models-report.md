# 05 · Django models

Phase 2 adds 17 concrete models across 11 domain apps, reusing core and adding ten apps. The model count excludes Django auth and content types.

| Domain | Models |
| --- | --- |
| core | Workspace, StoredAsset |
| airwriting | WritingSession, Stroke |
| gestures | GestureEvent |
| recognition | RecognitionResult |
| ocr | OCRResult |
| datasets | Dataset, DatasetSample, DatasetVersion, DatasetVersionSample |
| training | TrainingJob, TrainingMetric |
| model_registry | ModelVersion |
| ai_assistant | AICorrection |
| documents | Document |
| preferences | UserPreference |

Session and training transitions lock records in transactions. Snapshot publication copies labels, artifact references, provenance and consent, with validation of writer, recording and augmentation splits. Recognition output remains immutable through normal model writes. A correction keeps both suggestion and original source text. The registry distinguishes artifact metadata, historical inference evidence, integration, training, evaluation and activation.

Camera frame storage, ingestion validation, account ownership, training workers, OCR and AI processing are deferred. Prefer the domain services for writes and avoid unvalidated bulk changes.
