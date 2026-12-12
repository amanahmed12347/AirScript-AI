# Database schema

AirScript uses MySQL InnoDB and Django migrations. The schema starts from the Phase 1 auth and content-type baseline. This phase implements the 17 entities in the [data dictionary](docs/phase-2/04-data-dictionary.md). Ownership, lifecycle and transaction rules are described in the [architecture](docs/phase-2/02-database-architecture.md) and [ER diagram](docs/phase-2/03-entity-relationship-diagram.md).

Use model saves and the domain services for writes. QuerySet bulk methods bypass application validation. MySQL checks protect structural bounds and uniqueness, and cross-row validation occurs in the service transaction. Future ingest services should use bounded batches and scoped ownership.
