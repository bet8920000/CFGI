# Complete CFGI technical audit

**Audited repository:** `https://github.com/bet8920000/CFGI`
**Audited commit:** `54451c2a430a4cc46f6570ba1c4184f4fdeb6b6d` (`security: enforce anonymous synthetic identifiers`)
**Review date:** 2026-12-06
**Scope:** inspection of the complete version-controlled tree, code and documentation review, static review of SQL and GitHub Actions, dependency checks, execution of Python tests, and targeted probes. No version-controlled repository files were intentionally modified.

## Technical conclusion

CFGI is a useful, readable prototype/portfolio project with reproducible synthetic data, a small Python test suite that passes, declarative SQL controls, and responsible-use documentation. It is not yet a coherent end-to-end implementation: two rule engines diverge, the validator does not enforce synthetic mode or the governance metadata that the documentation calls mandatory, several pipeline rules do not respect their time windows, and CI does not run PostgreSQL verification.

This audit rates the project **58/100**. The score reflects that the foundation is on track to reach 80, but is not suitable for real data or production. The main risk is not an observed remote code execution vulnerability, but the combination of stated privacy controls that are not enforced, potentially incorrect analytical decisions, and a SQL/RLS layer that is neither integrated nor validated on a real instance.

## Scope and execution evidence

The audit inspected **40 version-controlled files** on `main`, including approximately 11,827 lines added in the audited commit; the synthetic CSV contains 10,000 records and 11 columns.

Checks run in a temporary virtual environment outside the repository:

- `python -m pytest -W error`: **18 passed**.
- `ruff check src tests scripts dashboard`: **All checks passed**.
- `bandit -r src scripts dashboard -q`: no findings reported.
- `python -m compileall`: passed.
- Targeted probes of ingestion and rules: confirmed the defects described below.
- `psql`: unavailable; no real PostgreSQL, migration, or `sql/verify_security_baseline.sql` execution was performed.

Therefore, this audit did run the Python tests and static analyses. It does not claim that PostgreSQL, the browser dashboard, or GitHub Actions were run.

# A. Repository inventory

## Structure

- `.github/workflows/security.yml`: the sole CI workflow for security, CodeQL, secret scanning, and textual SQL checks.
- `src/cfgi/`: main pandas-based pipeline for generation/ingestion, detection, and evaluation.
- `src/cfgi_detection/`: second engine based on `Event` objects, with three rules.
- `tests/`: 18 tests across the legacy engine, pipeline, and structural SQL checks.
- `sql/`: two migrations, two rollbacks, and a catalog verifier.
- `dashboard/app.py`: Streamlit/Plotly dashboard.
- `data/synthetic/cfgi_events.csv`: public synthetic fixture with 10,000 records.
- `reports/metrics.json`: recorded pipeline metrics.
- `docs/`: architecture, dictionary, scenarios, testing, privacy, threat model, verification, and prior audit.
- `README.md`, `SECURITY.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `.env.example`, `.gitignore`, `LICENSE`, `requirements.txt`, `pyproject.toml`.

## Components and classification

| Component | Classification | Evidence and observation |
|---|---|---|
| Synthetic generator | **Functional and tested** | `src/cfgi/synthetic.py`, `tests/test_pipeline.py`; reproducibility and 10,000 records verified. This alone does not ensure that external inputs are synthetic. |
| CSV ingestion/normalization | **Partial** | `src/cfgi/ingestion.py`; validates basic columns/types/nulls/duplicates, but does not require `merchant_id`, `scenario`, `is_simulated`, authorization, classification, or token format. |
| Main pandas engine | **Defective** | `src/cfgi/detection.py`; generates signals, but repetition and device rules ignore time windows and do not filter rejected statuses. |
| `cfgi_detection` engine | **Functional and tested** as an isolated unit | `src/cfgi_detection/rules.py`, `tests/test_detection.py`; includes only velocity, amount, and multi-device rules and is not the engine used by `scripts/run_demo.py`. |
| Evaluation and metrics | **Functional and tested** for the fixture | `src/cfgi/evaluation.py`, `reports/metrics.json`; measures synthetic labels, not production performance or calibration. |
| Dashboard | **Partial** | `dashboard/app.py`; visualizes the happy-path CSV, but does not abort when validation is invalid and depends on the defective pandas pipeline. |
| PostgreSQL schema | **Partial** | `sql/001_security_baseline.sql`, `sql/002_detection_schema.sql`; defines entities, RLS, and a trigger, but has no executable integration or complete auditor policies. |
| Rollbacks | **Partial** | `sql/rollback_*.sql`; they are conservative, but rollback 001 does not restore RLS/permissions, and 002 drops tables with potential dependencies. |
| CI/CD | **Functional without PostgreSQL tests** | `.github/workflows/security.yml`; runs Python checks and scans, but does not start PostgreSQL, pin actions by SHA, or generate an SBOM/full dependency audit. |
| Tests | **Functional and tested**, with insufficient coverage | All 18 tests pass, but much of SQL security is checked by text search, and integration, authorization, comprehensive privacy, and temporal regression tests are missing. |
| Documentation | **Partial** | Coverage is broad, but `docs/TESTING.md` says there are 17 tests while the suite has 18; `docs/VERIFICATION.md` describes the three-rule legacy engine, not the five-rule pipeline. |

# B. Python code audit

## Positive findings

`src/cfgi/synthetic.py` sets a seed, marks `is_simulated=True`, uses synthetic identifiers, and creates reproducible scenarios. `src/cfgi/evaluation.py` calculates precision, recall, FPR, FNR, and F1 without presenting the score as a probability. `tests/test_detection.py` covers positives, normal activity, window boundaries, and rejected events for the legacy engine.

The run produced 18 passing tests, clean Ruff results, and no Bandit findings. This validates the consistency of the covered happy path, not the privacy or PostgreSQL guarantees that those tests do not represent.

## Ingestion and validation defects

1. `src/cfgi/synthetic.py:8-11` defines `REQUIRED_COLUMNS` with only eight columns. The generated dataset also includes `merchant_id`, `scenario`, and `is_simulated`, but `src/cfgi/ingestion.py:26-43` neither requires nor validates them.
2. `src/cfgi/ingestion.py:37-42` accepts a row with `user_id="Real Name"`, `device_id="real-device"`, and no `is_simulated`, as long as the eight basic columns are present. The executed probe returned `accepted=1`, `valid=True`.
3. The anti-PII test in `tests/test_pipeline.py:37-48` checks only `user_id` and `device_id`; it does not inspect all CSV values, including `merchant_id`, or require synthetic formatting for every entity.
4. There is no validation of `transaction_status` against an allowlist, `is_simulated == True`, permitted `scenario`, empty/blank identifiers, or consistency between `risk_label` and scenario.
5. The documentation says governance metadata is mandatory (`docs/DATA_DICTIONARY.md:27`), but no Python layer receives or checks `classification`, `authorization_ref`, `purpose`, `legal_basis_review_ref`, `retention_until`, `schema_version`, or `checksum`.

## Pandas engine defects

1. `src/cfgi/detection.py:46-48` counts repetitions by key across the entire DataFrame. The definition specifies a `10m` window, but two events a day apart produce `REPEATED_003`; the executed probe confirmed this.
2. `src/cfgi/detection.py:50-52` counts distinct devices for a user across the entire dataset. The definition specifies `24h`, but four events separated by several days produce `DEVICE_CHANGE_002`; the probe confirmed this.
3. `src/cfgi/detection.py:36-40` does not filter `transaction_status == "APPROVED"`. A `DECLINED` event for 20,000 produced a signal in the executed probe.
4. Rule `BEHAVIOR_SHIFT_004` calculates the median using the entire dataset, potentially including the event itself and later data (`src/cfgi/detection.py:55-57`). This causes temporal leakage and means the result does not represent a historical baseline available at decision time.
5. The evidence for `REPEATED_003` and `DEVICE_CHANGE_002` states a window that the calculation did not apply. This reduces semantic reproducibility: the JSON explains a different condition from the one actually evaluated.
6. `src/cfgi/detection.py:62-64` sets `human_review_required` based on whether signals exist, but does not enforce `is_simulated`, authorization, or dataset review before processing.

## Architectural duplication

There are two incompatible implementations:

- `src/cfgi/detection.py`: five rules, pandas, IDs `DEVICE_CHANGE_002`, `REPEATED_003`, and `BEHAVIOR_SHIFT_004`.
- `src/cfgi_detection/rules.py`: three rules, `Event` objects, ID `NEW_DEVICE_002`, no repetition or behavioral deviation.

`src/cfgi_detection/rules.py` is not called by `scripts/run_demo.py` or `dashboard/app.py`. `docs/VERIFICATION.md:7` presents it as the main engine, while `README.md:75` and `docs/SCENARIOS.md` describe the five-rule pandas engine. The probe showed that the legacy engine returns `NEW_DEVICE_002`, different from `DEVICE_CHANGE_002`.

There is also a version inconsistency: `pyproject.toml:7` declares `0.1.0`, `src/cfgi/__init__.py:1` declares `0.2.0`, and `CHANGELOG.md` contains both versions. This can lead to ambiguous releases and rule traceability.

# C. SQL/PostgreSQL audit

## Positive design elements

`sql/001_security_baseline.sql` contains keys, FKs, classification/status checks, RLS, and an append-only trigger for `audit_events`. `sql/002_detection_schema.sql` defines rules, signals, cases, evidence, and indexes. Rule names and versions are present in the logical design, and `sql/verify_security_baseline.sql` can query the catalog.

## Risks and defects

1. **Auditor RLS is incomplete.** `sql/001_security_baseline.sql` enables RLS on `datasets`, `fraud_events`, and `audit_events`, but creates only a read policy for `audit_events` intended for `cfgi_auditor`? No: the existing `audit_events_auditor_policy` is indeed defined in 001 as `FOR SELECT TO cfgi_auditor USING (true)` only; by contrast, in `sql/002_detection_schema.sql`, RLS is enabled on `detection_rules`, `risk_signals`, `fraud_cases`, and `evidence`, but there are no `FOR SELECT TO cfgi_auditor` policies. A SQL grant does not replace an RLS policy. Auditor access to those tables may return zero rows.
2. `sql/002_detection_schema.sql:67-78` allows the application role to read/write based on `current_setting('app.role')`, but there is no tenant isolation. The authorization model is a session-global GUC, not a policy based on `tenant_id` or an equivalent.
3. The architecture acknowledges that tenant isolation is required in `docs/ARCHITECTURE.md:80-85`, but the schema does not include `tenant_id` in the main analytical entities.
4. `FORCE ROW LEVEL SECURITY` is not used. The table owner or a role with elevated privileges can bypass RLS, a residual risk mentioned in the documentation but not addressed through deployment configuration.
5. The schema allows `is_simulated=false` in `fraud_events` and does not require public/synthetic datasets to contain only synthetic data. A default value is not a constraint.
6. `datasets.authorization_ref`, `legal_basis_review_ref`, and `retention_until` are optional, despite being declared mandatory in `docs/DATA_DICTIONARY.md:27`. `owner_name` is mandatory, but there is no control to prevent it from containing personal data.
7. `sql/001_security_baseline.sql` grants `INSERT` on `datasets` to `cfgi_app` without a transition policy that limits who can move a dataset to `APPROVED` or `INGESTED`.
8. `audit_events` is append-only against UPDATE/DELETE, but no trigger guarantees the actor's actual identity, an event checksum, or minimized `metadata`. An application role authorized to insert can write arbitrary values.
9. `sql/rollback_001_security_baseline.sql` drops policies and the trigger, but does not revoke grants or disable RLS. It is not a symmetric rollback of the created state.
10. `sql/rollback_002_detection_schema.sql` drops tables in a reasonable order for some FKs, but is not protected by a test mode and does not check for external dependencies before dropping structures.
11. `CREATE TABLE IF NOT EXISTS` avoids failing when a table already exists, but also does not detect drift in columns, types, constraints, or policies. There is no schema migration/versioning tool beyond manual scripts.

Real PostgreSQL was not run because `psql` was not installed. Therefore, the exact effects of permissions, RLS, and the `audit_logs` view must be confirmed on an ephemeral instance before they can be considered verified.

# D. Security audit

## Controls in place

`SECURITY.md` covers responsible disclosure, MFA/branch protection, rotation, least privilege, and incident response. `.github/workflows/security.yml` runs pytest, Ruff, Bandit, Gitleaks, Dependency Review, CodeQL, and a SQL deny-list. `.gitignore` and `.env.example` reflect the correct intent not to version secrets.

## Risks

1. **GitHub Actions are not pinned to commit SHAs.** `.github/workflows/security.yml:15,20,40,46,49,54` uses major tags (`@v4`, `@v5`, `@v2`, `@v3`). This leaves a larger supply-chain attack surface than recommended for a repository presented as security-focused.
2. **Dependencies have no lockfile or hashes.** `pyproject.toml` and `requirements.txt` use broad ranges. There is no `poetry.lock`, `uv.lock`, `requirements.txt` with hashes, SBOM, or `pip-audit`/equivalent in CI.
3. **Secret scanning is only a partial privacy guarantee.** Gitleaks detects known secrets, but does not prove the absence of PII. The anti-PII test is incomplete and does not run across every fixture field.
4. **The workflow does not run PostgreSQL.** The “SQL policy check” step only uses grep (`.github/workflows/security.yml:56-59`); it does not apply migrations or test privileges, RLS, triggers, or rollback.
5. **The repository does not declare branch protection, commit signing, or mandatory review.** `SECURITY.md` recommends these, but that is not evidence they are configured in GitHub.
6. **The workflow runs `scripts/run_demo.py`, which writes the CSV and `reports/metrics.json`.** There is no step that fails if those version-controlled files change after execution. A pre-existing report could therefore become out of sync without CI detecting it.

Bandit found no issues in the analyzed code, but that result does not cover SQL configuration, PostgreSQL permissions, third-party dependencies, or fraud logic.

# E. Privacy audit

## Correct aspects

The inspected CSV contains 10,000 rows, with `is_simulated=True` in all rows, and the visible identifiers use synthetic prefixes. No emails, phone numbers, national ID numbers, or names were observed in the inspected primary fields. `docs/PRIVACY.md`, `docs/RESPONSIBLE_USE.md`, and `docs/THREAT_MODEL.md` set clear limits: no re-identification, no irreversible decisions, and human review.

## Gaps

1. The non-identification policy is documented, but not enforced by `validate_and_normalize()`. The probe using `Real Name` was accepted.
2. The privacy test checks only `user_id` and `device_id`, not every column or every fixture. The prohibited markers are a small, easily evaded deny-list.
3. The dashboard displays `user_id` and implicitly `device_id` through selected columns and allows inspection of up to 500 rows; there is no authorization control, actual export restriction, role-based masking, or access audit (`dashboard/app.py:36-40`). It is acceptable as a local synthetic analysis tool, not a production service.
4. The SQL schema retains `account_token`, `owner_name`, `actor_id`, and metadata without a technical policy for minimization, effective retention, verifiable deletion, or classification of each field.
5. `retention_until` is optional, and there is no job, trigger, or deletion/retirement procedure to enforce retention.
6. `checksum` appears in datasets/evidence, but is not calculated or verified in Python or SQL. Documenting a checksum is not the same as verified cryptographic integrity.

Privacy classification: **Partial**. The intent and public fixtures are appropriate; the acceptance boundary does not prevent real or identifiable data from entering.

# F. Testing and QA audit

## Executed results

The effective suite contains 18 tests, and all passed. Ruff and Bandit also passed in the temporary environment. The “17 tests” count in `docs/TESTING.md:12` is out of date.

## Existing coverage

- `tests/test_detection.py`: positives and negatives for the legacy engine.
- `tests/test_pipeline.py`: reproducibility, basic columns, partial duplicates, metrics, and user/device tokens.
- `tests/test_sql_security.py`: text search for constraints, RLS, grants, trigger, and entities.

## Missing coverage

- No tests run PostgreSQL, `psql`, migrations, RLS policies, roles, or rollback.
- `tests/test_sql_security.py` cannot detect a missing auditor policy on detection tables because it mainly checks for text fragments.
- No tests cover `transaction_status=DECLINED` in the pandas pipeline.
- No tests show that `REPEATED_003` respects 10 minutes or `DEVICE_CHANGE_002` respects 24 hours.
- No tests check for temporal leakage in the baseline for `BEHAVIOR_SHIFT_004`.
- No tests cover empty values, whitespace, governance columns, `is_simulated=False`, PII in `merchant_id`, invalid statuses, or external tokens.
- There are no load tests, property/property-based testing, mutation testing, contract tests between Python and SQL rules, or dashboard tests.
- The tests do not check that `reports/metrics.json` is bit-for-bit reproducible from the current pipeline.

# G. Prioritized list of defects and risks

## P0 — fix before using real data

1. **Acceptance of non-synthetic data and lack of an authorization gate.** `src/cfgi/ingestion.py:26-43`, `src/cfgi/synthetic.py:8-11`. Impact: contradicts the privacy policy and may introduce PII or unauthorized data.
2. **Incorrect time-based rules.** `src/cfgi/detection.py:46-52`. Impact: false positives and results that are not reproducible against the specification.
3. **Rejected events analyzed by the main pipeline.** `src/cfgi/detection.py:36-40`. Impact: signals on unapproved transactions.
4. **Two incompatible rule engines.** `src/cfgi/detection.py` versus `src/cfgi_detection/rules.py`. Impact: results, IDs, and documentation depend on the entry point.
5. **No PostgreSQL integration and incomplete auditor policies in the detection schema.** `sql/002_detection_schema.sql:60-78`. Impact: untested access control and possible invisibility to auditors.

## P1 — fix for a solid 80/100

6. Add real tenant isolation and review the use of `current_setting('app.role')`.
7. Make dataset metadata mandatory and verifiable; enforce `is_simulated=true` in public mode.
8. Add PostgreSQL integration tests in CI using an ephemeral service, non-privileged roles, RLS, the append-only trigger, and rollback.
9. Pin actions by SHA; add a lockfile/hashes, SBOM, and dependency vulnerability auditing.
10. Fix the behavioral baseline to use only prior history and define how sparse data is handled.
11. Make the dashboard reject invalid datasets and avoid presenting it as an authorized surface.

## P2 — quality and maintainability

12. Unify the package version, changelog, and rule version.
13. Update `docs/TESTING.md` from 17 to 18 tests and correct `docs/VERIFICATION.md` to describe the actual engine.
14. Add drift checks across `reports/metrics.json`, the generator, and rules.
15. Add BEC, beneficiary-change, reconciliation, and context scenarios only when a data specification and false-positive evaluation exist.

# H. Technical score out of 100

| Area | Weight | Score | Reason |
|---|---:|---:|---|
| Architecture and consistency | 15 | 8 | Good modularity and documentation; two incompatible engines and no integrated SQL flow. |
| Python and code quality | 15 | 10 | Readable, partially typed, and clean lint; defective validation and windows. |
| Detection/fraud | 15 | 8 | Five reproducible rules in the test dataset; synthetic metrics and incorrect temporal semantics. |
| PostgreSQL/SQL | 15 | 7 | Good declarative skeleton; incomplete auditor RLS, no real execution, and no tenant isolation. |
| Application security/CI | 15 | 9 | SAST, secret scanning, and CodeQL are present; actions are not pinned, there is no complete dependency gate, and no DB CI. |
| Privacy/GRC | 10 | 6 | Policies and public synthetic data are appropriate; input enforcement and retention are insufficient. |
| QA and testing | 10 | 6 | 18/18 Python tests pass; integration, temporal regression, and real security tests are missing. |
| Documentation/reproducibility | 5 | 4 | Extensive and candid about PostgreSQL, but test counts, engine, and version are inconsistent. |
| **Total** | **100** | **58** | **Useful technical prototype, not production-ready.** |

# I. Remediation plan to reach at least 80/100

## Phase 1 — pipeline integrity and privacy

1. Define a single event contract and remove `src/cfgi_detection/rules.py` or convert it into a facade for the canonical engine.
2. Extend `REQUIRED_COLUMNS` or explicitly separate `INPUT_COLUMNS` and `GOVERNANCE_COLUMNS`. By default, reject any dataset without `is_simulated`, classification, authorization, purpose, schema version, and checksum.
3. In public mode, require `is_simulated is True`, synthetic user/device/merchant tokens, and no disallowed columns. Validation must check all values, not a small deny-list.
4. Filter unapproved statuses before every rule, or formally define which rules may analyze rejections.
5. Implement real sliding windows for repetition and devices. Add tests with events outside the window.
6. Calculate behavioral deviation using a baseline strictly earlier than the event and document the minimum history.

## Phase 2 — SQL and authorization

7. Add `tenant_id` and tenant-based RLS policies to all entities. Separate ingestion, analysis, review, and migration roles.
8. Add explicit `FOR SELECT` policies for `cfgi_auditor` on `detection_rules`, `risk_signals`, `fraud_cases`, and `evidence`; also verify `audit_logs` on real PostgreSQL.
9. Review the use of `app.role`: control who can set the GUC, use verifiable connection identity/claims, and prevent an application role from elevating its own context.
10. Enforce checks for classification, retention, checksum, and simulation. Add triggers/procedures for authorized status transitions.
11. Complete rollback with explicit revocation/restoration and document which objects are intentionally not dropped.

## Phase 3 — testing and infrastructure

12. Add a CI job with PostgreSQL 15/16, apply `001` and `002`, run `verify_security_baseline.sql`, create test roles, and check SELECT/INSERT/UPDATE/DELETE with RLS.
13. Add tests for the append-only trigger, auditing, tenant isolation, auditor permissions, and rollback.
14. Add PII tests across every CSV column and tests that reject non-synthetic values.
15. Pin all GitHub Actions to full SHAs. Add a dependency lockfile/hash, `pip-audit`, and SBOM generation.
16. Make CI run the sample pipeline in a temporary directory or compare the working tree after it runs to prevent the report and fixture from becoming out of sync.

## Phase 4 — documentation and product

17. Align `pyproject.toml`, `src/cfgi/__init__.py`, `CHANGELOG.md`, rule IDs, and documentation.
18. Correct the test count and describe what actually ran in each document.
19. Clearly label metrics as synthetic and add intervals/segmentation when new scenarios are added; do not use the fixture's 86.7% recall as evidence of real performance.
20. Keep the dashboard as a local synthetic analysis tool or add authentication, authorization, access auditing, and export controls before presenting it as a service.

These phases would raise the score above 80 if PostgreSQL tests pass and the five P0 defects are fixed; that score should not be assigned based on documentation or anticipated synthetic metrics.

## Internal evidence sources

- `README.md`
- `SECURITY.md`
- `.github/workflows/security.yml`
- `pyproject.toml`, `requirements.txt`, `.env.example`, `.gitignore`
- `src/cfgi/ingestion.py`, `src/cfgi/synthetic.py`, `src/cfgi/detection.py`, `src/cfgi/evaluation.py`
- `src/cfgi_detection/rules.py`
- `sql/001_security_baseline.sql`, `sql/002_detection_schema.sql`, `sql/rollback_*.sql`, `sql/verify_security_baseline.sql`
- `tests/test_detection.py`, `tests/test_pipeline.py`, `tests/test_sql_security.py`
- `dashboard/app.py`
- `docs/ARCHITECTURE.md`, `docs/DATA_DICTIONARY.md`, `docs/PRIVACY.md`, `docs/RESPONSIBLE_USE.md`, `docs/SCENARIOS.md`, `docs/TESTING.md`, `docs/THREAT_MODEL.md`, `docs/VERIFICATION.md`, `docs/REPOSITORY_AUDIT.md`, `docs/PORTFOLIO_EVALUATION.md`
- `data/synthetic/cfgi_events.csv`, `reports/metrics.json`
