# CFGI PostgreSQL Practices

CFGI's PostgreSQL layer separates the input dataset, normalized events, versioned rules, signals, cases, evidence, and audit records. The migrations do not turn the prototype into a production service; they establish verifiable controls for a test database or a reviewed deployment.

## Application Order

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/001_security_baseline.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/002_detection_schema.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/003_postgresql_hardening.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/verify_security_baseline.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/verify_postgresql_hardening.sql
```

Migration `003` does not delete tables or data. It strengthens schema permissions, enables `FORCE ROW LEVEL SECURITY`, creates explicit read policies for `cfgi_auditor`, sets a secure `search_path` for the audit trigger, and adds integrity constraints for amounts, checksums, and metadata.

## Implemented Controls

`cfgi_app` cannot create objects in `public` or update or delete `audit_events`. The audit trail retains the append-only trigger from `001_security_baseline.sql`. The main tables are subject to `FORCE ROW LEVEL SECURITY`, so the table owner is also subject to RLS. Superusers and infrastructure administrators remain a separate boundary.

The `cfgi_auditor` role receives read permissions and `FOR SELECT` policies on all analytical tables. This avoids mistaking a `GRANT SELECT` for effective authorization when RLS is enabled.

The application continues to use `app.role` to distinguish `ingestion`, `analysis`, and `service`. This context must be set with `SET LOCAL` from a trusted connection layer. The migration does not present a session GUC as multi-tenant isolation. Real tenants require adding `tenant_id`, identity claims, and per-tenant policies in a later migration.

## Enterprise Roles and RLS

Migration `003` creates `NOLOGIN` group roles. Human, service, or CI accounts are provisioned separately and receive only the role they need.

| Role | Main RLS permissions |
|---|---|
| `cfgi_ingestion` | Inserts datasets in `PENDING_REVIEW` and synthetic events. Does not modify signals, cases, or audit records. |
| `cfgi_analysis` | Reads approved datasets and events. Creates or updates signals, cases, and evidence subject to their constraints. |
| `cfgi_reviewer` | Reads the complete case file and only updates signal and case statuses within the permitted transitions. |
| `cfgi_auditor` | Explicitly read-only access to datasets, events, rules, signals, cases, evidence, and `audit_logs`. |
| `cfgi_migrator` | Separate operational role for approved migrations. Its table privileges are used outside the runtime. |

The legacy `cfgi_app` role is retained for compatibility with the prototype and its `app.role`-based policies. The new roles are the recommended path for enterprise integration because primary authorization is expressed through the PostgreSQL role and the RLS policy.

## Operational Best Practices

- Apply migrations with a migrator role separate from the runtime role.
- Use `-v ON_ERROR_STOP=1` and an ephemeral database for each validation.
- Do not provide credentials in scripts or grant `CREATE` to the application role.
- Keep `audit_events` as a history of corrections: record each correction as a new event.
- Treat `FORCE ROW LEVEL SECURITY` and the append-only trigger as database controls, not substitutes for administrator segregation, encryption in transit, verified backups, and monitoring.
- Run `sql/verify_security_baseline.sql` first, then `sql/verify_postgresql_hardening.sql`.

## Rollback

`sql/rollback_003_postgresql_hardening.sql` removes the new policies, the constraints from `003`, `FORCE` mode, and the `CREATE` restriction in `public`. It does not delete data or revoke the original policies and permissions from `001` and `002`; restoring an exact prior state requires reapplying a reviewed privileges script.

## Diagrams

![CFGI architecture](assets/cfgi-architecture.png)

![CFGI PostgreSQL controls](assets/postgresql-controls.png)

The diagrams are generated from [`docs/assets/cfgi-architecture.mmd`](assets/cfgi-architecture.mmd) and [`docs/assets/postgresql-controls.mmd`](assets/postgresql-controls.mmd).

The enterprise operating model is in [`docs/ENTERPRISE_OPERATING_MODEL.md`](ENTERPRISE_OPERATING_MODEL.md), with its source diagram in [`docs/assets/enterprise-operating-model.mmd`](assets/enterprise-operating-model.mmd). It distinguishes implemented controls, prepared controls, and capabilities that still require infrastructure or operations.
