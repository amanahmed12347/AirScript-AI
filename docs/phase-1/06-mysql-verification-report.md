# 06 · MySQL verification

MySQL Community Server 8.4.10 was installed using the official Windows ZIP into the ignored project tool directory. The server listens on 127.0.0.1:3306 with its own data directory. The application uses a restricted airscript_app account and the airscript_ai schema. Automated tests use a separate airscript_test account and schema. Administrator credentials were used only for provisioning and a graceful shutdown.

- All 14 Django auth and contenttypes migrations applied against the application schema.
- Three automated tests exercised real MySQL readiness, Unicode storage with an InnoDB/utf8mb4 table, and transaction rollback.
- Wrote a synthetic Unicode row, shut down MySQL, observed liveness HTTP 200/readiness HTTP 503, restarted MySQL and observed readiness HTTP 200. Read the same Unicode row and removed it.
- Restarted Django separately, then verified both liveness and readiness on the new process.

The first immediate MySQL restart encountered an InnoDB file lock while the previous instance was closing. Starting after it exited recovered the original data directory.
