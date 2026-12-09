# CFGI — Repository Audit

Date: 2026-12-06

## Initial state

The repository already contained a public security baseline: Apache-2.0 license, `SECURITY.md`, threat model, responsible use policy, PostgreSQL migration with RLS and append-only auditing, basic Python rules, and CI with pytest, CodeQL, Gitleaks, Dependency Review, and SQL validation.

## Existing components verified

| Area | Initial status | Evidence |
|---|---|---|
| Explainable rules | Partial | `src/cfgi_detection/rules.py` |
| Positive/negative tests | Partial | `tests/test_detection.py` |
| PostgreSQL schema | Partial | `sql/001_security_baseline.sql` |
| RLS and permissions | Defined; catalog verification prepared | `sql/verify_security_baseline.sql` |
| Append-only auditing | Implemented in migration | trigger `audit_events_append_only` |
| Synthetic dataset 10,000+ | Missing | Implemented in this extension |
| CSV ingestion and validation | Missing | Implemented in this extension |
| Reproducible metrics | Missing | Implemented in this extension |
| Dashboard | Missing | Implemented in this extension |
| Runnable PostgreSQL integration | Partial | SQL available; requires a test instance |

## Initial debt and risks

1. The rules operated on small Python objects rather than a reproducible DataFrame pipeline.
2. There was no large synthetic source for measuring detection and quality.
3. There was no machine-readable metrics output.
4. The test suite did not yet cover CSV, duplicates, nulls, and timestamps.
5. PostgreSQL verification depended on running `psql` against a test database.
6. There was no dashboard for inspecting actual pipeline results.
7. The engine must not be confused with a people classifier; that limitation is retained.

## Implemented priorities

- P0: reproducible synthetic data with no real information.
- P0: ingestion, validation, normalization, and rejection of invalid inputs.
- P0: deterministic rules with evidence and version.
- P0: evaluation from generated `risk_label`, with no fabricated results.
- P1: Streamlit/Plotly dashboard.
- P1: expanded CI with lint, Bandit, and sample pipeline and test execution.
- P1: external reproduction documentation.

## Explicitly pending

Execution against PostgreSQL requires an ephemeral or CI instance with PostgreSQL available. The repository includes a migration, rollback, and catalog verifier; a PostgreSQL integration test is not declared passed until it has been run in that environment.
