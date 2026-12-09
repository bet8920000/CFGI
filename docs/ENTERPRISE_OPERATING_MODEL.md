# CFGI Enterprise Operating Model

Large organizations do not rely on a single rule or tool. They separate governance, development, security, operations, and recovery. This model shows how those practices fit with the components already in CFGI.

![CFGI enterprise operating model](assets/enterprise-operating-model.png)

## How to read the diagram

Green means implemented in the repository or its migrations. Yellow means prepared in documentation or SQL, but requires a deployment operation. Red means a capability that still needs to be built and tested. Blue represents a component in the current workflow.

## Practices that already fit CFGI

Changes must go through an issue and a pull request review. The current workflow runs pytest, Ruff, Bandit, CodeQL, Gitleaks, and Dependency Review. SQL migrations have apply and rollback scripts, as well as catalog verifiers. The engine produces explainable signals and retains human review.

The database separates the application role from the auditor and migrator roles. RLS, `FORCE ROW LEVEL SECURITY`, least-privilege permissions, and append-only auditing are defined in the migrations. Datasets include classification, purpose, authorization, retention, schema version, and checksum as part of the governance contract.

## Practices a company must operate beyond the code

A platform team must run encrypted backups, verify their integrity, and practice restores in an isolated database. A security team must review access regularly, rotate secrets, and maintain incident runbooks. An operations team must define metrics, alerts, SLOs, and response owners.

Tenant review is not considered resolved by `app.role`. CFGI still needs `tenant_id`, identity claims, and tenant-level RLS policies before it can claim multi-tenant isolation. Environment promotion, observability, backups, and incident response also require infrastructure integration.

## Recommended change workflow

1. Record the change and its impact on privacy, rules, and SQL.
2. Open a pull request with positive and negative fixtures.
3. Run CI and review security and dependency results.
4. Apply migrations to an ephemeral database and run both verifiers.
5. Promote to a test environment with synthetic data.
6. Validate metrics, RLS permissions, auditing, and rollback.
7. Obtain human approval before any operational action.
8. Record the deployed version and maintain a rollback plan.

This workflow extends the existing architecture without inventing banking integrations, real personal data, or automated decisions about culpability.
