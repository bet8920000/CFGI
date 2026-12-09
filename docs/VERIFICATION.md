# Verification Evidence

These checks turn the project's guarantees into reproducible evidence.

## 1. Detection Engine

The canonical engine is in `src/cfgi/detection.py` and is used by both `scripts/run_demo.py` and `dashboard/app.py`. `src/cfgi_detection/rules.py` retains the typed `Event`/`Signal` API as a compatibility facade and delegates to the canonical engine; it contains no independent rules. The visible rules are `VELOCITY_005`, `AMOUNT_SPIKE_001`, `REPEATED_003`, `DEVICE_CHANGE_002` and `BEHAVIOR_SHIFT_004`. Each signal returns `rule_id`, `score` and structured evidence. It does not return a finding of guilt.

Run:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[test]'
pytest
```

`tests/test_detection.py` checks positive and negative patterns, window boundaries, rejected events and fixtures marked as synthetic.

## 2. Immutable Evidence

`sql/001_security_baseline.sql` creates `audit_events`, a `BEFORE UPDATE OR DELETE` trigger and the `prevent_audit_mutation()` function. An update or deletion must fail with `audit_events is append-only`.

## 3. Real PostgreSQL

Apply the migrations to a test database and run:

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/001_security_baseline.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/002_detection_schema.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/003_postgresql_hardening.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/verify_security_baseline.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/verify_postgresql_hardening.sql
```

Verification queries `pg_constraint`, `pg_policies`, `pg_trigger`, `pg_tables`, `has_schema_privilege` and `has_table_privilege`. Therefore, it does not rely solely on reading the SQL file: it checks the actual PostgreSQL catalog. The second migration adds `detection_rules`, `risk_signals`, `fraud_cases`, `evidence` and the compatible view `audit_logs`. The third adds `FORCE ROW LEVEL SECURITY`, explicit audit policies, integrity constraints and schema permissions.

## 4. Automated Tests

The suite includes positive detection tests, expected false-positive tests, structural security tests and configuration validation. For a PostgreSQL integration test, use an ephemeral test database and run the two queries above with a test administrator user.

Do not use real data. All repository fixtures are synthetic and have `is_simulated=true`.
