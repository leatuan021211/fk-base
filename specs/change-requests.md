# Change requests

Every proposed change to agreed scope, design or behaviour, and the decision. Rows are never deleted. Managed by `cr.py`; only the user decides.

| ID | Raised | Source | Affects | Change | Why requested | Status | Decided | By | Decision reason |
|---|---|---|---|---|---|---|---|---|---|
| CR-001 | 2026-12-09 | implementation | SYS-001, ADR-0004 → SYS-001 v2, ADR-0004 v2 | SYS-001/ADR-0004: align with what implementation showed | Implementation of TASK-002..004 showed five details that differ from the approved text: (1) B3 needs one exception, app.db.models -> app.features.*.models, because the Alembic model registry imports every feature's models; (2) .importlinter needs include_external_packages and a layers contract for B1 (wildcards work: spike passed); (3) the app and data networks are internal only in compose.prod.yaml, because dev publishes ports on 127.0.0.1; (4) dev runs the production web image, and hot reload is npm run dev on the host; (5) the first certificate uses make cert-init (placeholder cert, then certbot) instead of an HTTP-only server block. | implemented | 2026-12-09 | user | Accepted as implemented. |
| CR-002 | 2026-12-09 | implementation | SYS-001 | SYS-001: make types reads the OpenAPI offline | SYS-001 says make types regenerates the frontend types against the running api. TASK-010 builds the OpenAPI document from create_app without a server (infra/scripts/api_types.sh), so make types and the new make check-types gate (part of make check) need neither make up nor a database. | proposed | - | - | - |
