# 07 · Storage and privacy

StoredAsset records a workspace owner, opaque relative key, byte length, digest, category and lifecycle. The private storage backend verifies that a resolved path stays under its root, including through symlinks, and exposes no URL. Tests passed for writing and reading a synthetic private file, traversal rejection, invalid metadata and protection of in-use assets.

The application has no auto-delete hooks or media routes. The retention and failed-cleanup protocol is documented in [STORAGE_POLICY.md](../../STORAGE_POLICY.md). Content inspection and upload limits over actual file streams belong to a later ingestion phase. Private text, image references and filenames stay outside public serializers.

Rerunning the Qwen environment audit still found one unique DiskCache advisory. The database seed contains only the published checksum, basename, runtime metadata and historical Phase 1 evidence. The model file was preserved and Phase 2 did not load it. [DiskCache advisory](https://osv.dev/vulnerability/PYSEC-2026-2447)
