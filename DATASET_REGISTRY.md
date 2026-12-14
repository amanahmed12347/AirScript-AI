# Dataset registry

There are no registered datasets. Future entries must record an ID/version, consent and license, collection scope, modality, storage and manifest identifiers, split strategy, sample counts after validation, checksums, and retention. Keep private recordings and samples in ignored data directories and store metadata in MySQL. CI uses synthetic fixtures.

Phase 2 added Dataset, DatasetSample, DatasetVersion and DatasetVersionSample persistence. Published versions protect membership, freeze labels and artifact references, copy provenance, and enforce split isolation by sample, writer, recording and augmentation lineage. The only created samples in verification were synthetic, in isolated test transactions. See the [data dictionary](docs/phase-2/04-data-dictionary.md).

Phase 4 uses two public MediaPipe task fixtures in inference tests. The fixture directory records the source, license and SHA-256 for each image. [Hand inference fixtures](backend/tests/fixtures/README.md)
