# Storage policy

Application-managed artifacts use the existing private Django storage backend under the ignored storage directory. Store a generated key, size, MIME type and SHA-256 with each asset. The original name is private display metadata, never a storage key. The backend has no media routes and cannot generate public URLs. Manifests, reports, sample images and model checkpoints remain filesystem objects.

Phase 2 registers metadata only. Future uploads must use a private temporary file, enforce size and verify type and checksum before publishing it. Never use client filenames as paths. Resolved-path checks reject symlink escapes. Restrict filesystem access to the app operator. Keep the existing Qwen checkpoint in its configured location. Its seeded registry metadata stores a basename and known checksum, without a storage copy or an inference call.

Archive an asset to record retention intent. References use PROTECT and no ORM hook physically removes data. A future authorized purge must verify ownership and references in a transaction, record pending cleanup, and delete bytes only after commit. Retain the tombstone and retry if deletion fails. Treat a missing file as idempotent completion only after verifying the generated key. Reconcile orphan files using a private manifest and human review. Existing and unrelated files are out of scope for deletion.

Phase 3 camera input, processed images and per-frame diagnostics are transient. The vision socket writes no images, recordings or asset rows. Repository screenshots use simulated camera feeds. User-camera screenshots should remain under ignored local storage, if needed.
