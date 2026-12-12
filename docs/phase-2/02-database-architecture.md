# 02 · Database architecture

A seeded local workspace owns sessions, assets, datasets, documents, preferences and registry entries. Dependent rows derive ownership from their parent. Foreign keys provide relational integrity and model validation checks cross-workspace and cross-domain relationships. A future authenticated deployment must authorize the resolved Workspace on each operation.

MySQL 8.4 uses InnoDB and utf8mb4. BigAutoField keys keep FK indexes compact. UUIDs are exposed instead of numeric IDs. JSON is confined to bounded trajectories, candidates, box metadata and technical configuration. Store per-stroke points with relative integer milliseconds and optional depth and confidence. Bulk media belongs to private storage.

Use atomic locks for lifecycle changes, preference writes and snapshot publication. Session transitions are created → active/cancelled, active → paused/completed/cancelled and paused → active/completed/cancelled. Training transitions are queued → running/cancelled and running → completed/failed/cancelled. Terminal rows retain their transition timestamps. Model or AI inference stays outside Django persistence.

Snapshot publication takes an explicit split assignment. It enforces one split per sample, writer, recording and augmentation lineage, then freezes the sample metadata and artifact references. Missing writer/recording identifiers limit leakage detection to available provenance. Future ingestion policies define when identifiers are mandatory and how to de-duplicate between independently published versions.

## Deletion and retention

Cascade children that carry no independent provenance. Protect published manifests, training inputs, registered model artifacts, reference outputs and correction sources. Preserve documents and OCR evidence when their optional session link is removed. Store asset metadata indefinitely while referenced. A future approved cleanup workflow may physically remove an archived file after references are resolved, retaining a retryable tombstone if cleanup fails. No automatic purge runs in Phase 2.

## Boundaries

Loopback persistence uses Django CSRF and a strict same-origin rule for writes. Production disables the unauthenticated single-workspace persistence surface. No database roles, API keys, physical camera IDs or user-identifying writer values are required. Authentication, retention jobs, real upload content checks, live model or OCR operation, dataset collection and feature-specific APIs are deferred. [Data dictionary](04-data-dictionary.md) · [Relationships](03-entity-relationship-diagram.md)
