# Changelog

## 0.2.1 — 2026-12-11

Excluded declined transactions from temporal detection context and added regression coverage for approved-event velocity windows. Added explicit auditor SELECT policies for GRC registers, replaced numeric project ratings with a qualitative readiness review, marked the earlier audit as a historical snapshot, and documented a synthetic risk, controls, SOX, PCI DSS, FFIEC, RSA Archer-style, and ERM practice on the project README and technical guide.

## 0.2.0 — 2026-12-06

Added a reproducible Python 3 pipeline with synthetic data generation, CSV ingestion, normalization, validation, deterministic detection, evaluation metrics, a Streamlit/Plotly dashboard and a 10,000-row public synthetic dataset. Added PostgreSQL detection entities, RLS policies, rollback migrations, a repository audit and verification documentation. Expanded CI with Ruff, Bandit and sample pipeline execution.

## 0.1.0 — 2026-12-06

Published the public CFGI baseline with Apache-2.0, security policy, threat model, responsible-use policy, PostgreSQL dataset/event/audit baseline, append-only audit trigger, RLS, secret scanning, CodeQL, Dependency Review and initial Python rule tests.
