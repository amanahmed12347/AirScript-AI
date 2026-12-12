# 03 · Entity relationships

```mermaid
erDiagram
    WORKSPACE ||--o{ WRITING_SESSION : owns
    WORKSPACE ||--o{ STORED_ASSET : owns
    WORKSPACE ||--o{ DATASET : owns
    WORKSPACE ||--o{ DOCUMENT : owns
    WORKSPACE ||--o{ MODEL_VERSION : registers
    WORKSPACE ||--o| USER_PREFERENCE : configures
    WRITING_SESSION ||--o{ STROKE : contains
    WRITING_SESSION ||--o{ GESTURE_EVENT : records
    WRITING_SESSION ||--o{ RECOGNITION_RESULT : yields
    WRITING_SESSION o|--o{ OCR_RESULT : associates
    WRITING_SESSION o|--o{ DOCUMENT : originates
    DATASET ||--o{ DATASET_SAMPLE : collects
    DATASET ||--o{ DATASET_VERSION : publishes
    DATASET_SAMPLE o|--o{ DATASET_SAMPLE : augments
    DATASET_VERSION ||--o{ DATASET_VERSION_SAMPLE : freezes
    DATASET_SAMPLE ||--o{ DATASET_VERSION_SAMPLE : provides
    DATASET_VERSION ||--o{ TRAINING_JOB : supplies
    DATASET_VERSION o|--o{ MODEL_VERSION : provenance
    TRAINING_JOB ||--o{ TRAINING_METRIC : measures
    TRAINING_JOB o|--o| MODEL_VERSION : outputs
    MODEL_VERSION o|--o{ RECOGNITION_RESULT : produces
    MODEL_VERSION o|--o{ OCR_RESULT : produces
    MODEL_VERSION o|--o{ GESTURE_EVENT : classifies
    RECOGNITION_RESULT o|--o{ AI_CORRECTION : source
    DOCUMENT o|--o{ AI_CORRECTION : source
    STORED_ASSET o|--o{ WRITING_SESSION : drawing
    STORED_ASSET ||--o{ OCR_RESULT : image
    STORED_ASSET o|--o{ DATASET_SAMPLE : sample_artifacts
    STORED_ASSET o|--o{ DATASET_VERSION_SAMPLE : frozen_artifacts
    STORED_ASSET ||--o{ DATASET_VERSION : manifest
    STORED_ASSET o|--o{ MODEL_VERSION : checkpoint
```

Exactly one AI correction source is required. A model may be registered independently of local artifact creation or training. Optional session relations are nullable and preserve downstream documents and OCR entries.
