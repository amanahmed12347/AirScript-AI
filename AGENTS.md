# AirScript AI development rules

- Implement only the approved roadmap phase. Read DESIGN.md before frontend work.
- Prefer established libraries. Document official references, compatibility, license and pinned versions before adding a dependency.
- Keep Django, frontend, workers and ML modules independently testable. Use MySQL through the Django ORM and local controlled storage for large/private assets.
- Require unit tests for changed capabilities and separately verify real services. Use synthetic fixtures. Run the applicable checks and audits before checkpoints.
- Keep development loopback-only and offline-capable. External processing requires consent. Keep private files, credentials, datasets and weights outside Git.
- Preserve the original Qwen GGUF. Phase 1 allows only isolated compatibility testing.
- Update permanent records and Phase 1 reports with evidence and blockers. Review staged paths and changes before commit. Preserve Git history and repository visibility.
