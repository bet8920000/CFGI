# Portfolio Evaluation

This is a provisional evidence-based evaluation, not an external certification or a guaranteed score.

| Area | Weight | Evidence | Status | Provisional score |
|---|---:|---|---|---:|
| Architecture | 10 | `docs/ARCHITECTURE.md`, modular `src/cfgi/` | implemented and verified locally | 9 |
| Python | 15 | ingestion, validation, detection, evaluation, tests | implemented and verified locally | 13 |
| PostgreSQL | 10 | migrations, RLS, FORCE RLS, roles, constraints, rollback, catalog verifiers | implemented; live DB verification pending | 8 |
| Fraud detection | 15 | five deterministic rules and scenario lab | implemented; three scenario families planned | 11 |
| Security | 15 | RLS, least privilege, append-only trigger, CI scans, threat model | implemented; infrastructure admin residual risk | 13 |
| Privacy and GRC | 10 | privacy matrix with official sources and scope limits | documented; legal review still required | 8 |
| QA | 15 | 19 tests, Ruff, Bandit, reproducible metrics | verified locally; PostgreSQL integration pending | 12 |
| Documentation and reproducibility | 10 | README, audit, architecture, PostgreSQL practices, diagrams, dictionary, testing, changelog | implemented and verified locally | 9 |
| **Total** | **100** |  |  | **83** |

## Scoring limits

The score is a portfolio rubric estimate based on the evidence in this repository. It does not prove production readiness, regulatory compliance or absence of vulnerabilities. The score should be revisited after PostgreSQL integration tests, additional scenario rules and an independent technical review.

## Main gaps to reach 90+

1. Run isolated PostgreSQL integration tests in CI and publish their evidence.
2. Implement and test BEC, beneficiary-change and record-reconciliation rules.
3. Add API/service integration with parameterized SQL and authentication boundaries.
4. Add calibration analysis, threshold selection and segment-level drift monitoring.
5. Add container hardening, SBOM, pinned hashes and dependency vulnerability gates.
6. Add an independent review of privacy, legal applicability and threat model.
