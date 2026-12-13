# 06 · MySQL migrations

Reviewed generated migration files and MySQL SQL before applying 11 schema migrations and one seed migration. The application database reached 26 applied migrations with all 14 Phase 1 migration rows and original content types retained. The migration run also checked that existing auth user and group counts were unchanged.

The dedicated test schema applied the full history through pytest-django. In a separate check an empty isolated MySQL test schema applied all 26 migrations, reversed the AI correction table, and reapplied it. No migration reversal ran against the application schema.

MySQL 8.4.10 enforced foreign keys, unique keys, lifecycle and numeric checks, InnoDB and utf8mb4. Django tests covered rollback, Unicode and deletion behavior. The drift check found no pending model changes.
