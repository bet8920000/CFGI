# Testing Strategy

## Verified locally

```bash
ruff check src tests scripts dashboard
bandit -r src scripts dashboard -q
PYTHONPATH=src python3 scripts/run_demo.py
PYTHONPATH=src python3 -m pytest -W error
```

The current local run passed 19 tests, generated 10,000 synthetic events and produced `reports/metrics.json` from the executed pipeline.

## Test layers

Unit tests cover rule behavior, thresholds, time windows, rejected events and normal activity. Pipeline tests cover deterministic generation, required fields, validation failures, accepted records and metric calculation. Static SQL tests cover required constraints, RLS markers, privilege boundaries, append-only controls and required detection entities.

PostgreSQL integration tests are prepared through `sql/001_security_baseline.sql`, `sql/002_detection_schema.sql`, `sql/003_postgresql_hardening.sql`, `sql/verify_security_baseline.sql` and `sql/verify_postgresql_hardening.sql`. They require an isolated PostgreSQL instance. The repository does not claim those tests passed unless `psql` executes them successfully in CI or a test environment.

## Regression policy

A rule change requires a new `rule_version`, updated positive and negative fixtures, regenerated metrics, and review of false-positive and false-negative changes. Synthetic test metrics must never be presented as production performance.
