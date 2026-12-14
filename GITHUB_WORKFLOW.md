# GitHub workflow

Repository [amanahmed12347/AirScript-AI](https://github.com/amanahmed12347/AirScript-AI) was created with private visibility. The first main checkpoint was verified at `9caa948f8279b8edf4c94a26287eb1034455c1a0`.

Use `main` for stable checkpoints and a phase branch for implementation. Review the diff and staged paths, run relevant checks and audits, update documentation, commit, and verify the remote hash with `git ls-remote`. Keep private files outside the index. Never force-push or change repository visibility.

[Foundation CI](.github/workflows/foundation.yml) uses least-privilege permissions, locked dependencies, a scoped MySQL service account and synthetic fixture data. See the [GitHub verification report](docs/phase-1/10-github-and-ci-report.md).

Phase 2 uses `phase-2/database-architecture` from Phase 1's verified main commit. Publish checkpoints to the phase branch, verify the commit and Foundation workflow, and use a normal fast-forward to promote the verified phase. See the [Phase 2 GitHub report](docs/phase-2/11-github-and-ci-report.md).

Phase 3 uses `phase-3/webcam-opencv` from the verified Phase 2 main checkpoint. Foundation CI includes synthetic OpenCV tests alongside the existing MySQL service. [Phase 3 publication report](docs/phase-3/11-github-and-ci-report.md)

Phase 4 uses `phase-4/mediapipe-hand-tracking` from the verified Phase 3 promotion. Foundation CI installs the pinned hand model with `scripts/setup_hand_model.py` before pytest, so real-inference tests run without committing weights. See the [Phase 4 GitHub report](docs/phase-4/11-github-and-ci-report.md).
