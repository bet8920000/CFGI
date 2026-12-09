# Technical practices and controls

CFGI combines explainable fraud indicators with database controls and a reviewable delivery process. The diagram separates controls already present in the repository from controls that still need implementation or an authorized runtime environment.

![Technical practices and controls in CFGI](assets/technical-practices-solutions.png)

## Data and detection

The pipeline validates and normalizes incoming records before applying deterministic rules. Each signal carries supporting evidence for human review. Synthetic-only handling is the default project policy, but the current ingestion path does not enforce every privacy and authorization requirement; production use needs a separate acceptance gate.

## Database controls

The SQL migrations define least-privilege roles, row-level security, and append-only audit events. The repository includes verification scripts, but these database controls still need integration tests against an authorized PostgreSQL instance. A grant alone does not bypass row-level security; access must be allowed by both privileges and policies.

## Delivery and operations

The CI workflow runs code and dependency checks. SQL changes are versioned and include verification and rollback scripts. Tenant isolation, encrypted backup operations, tested restores, and operational incident runbooks remain deployment work rather than completed repository features.

The [enterprise operating model](ENTERPRISE_OPERATING_MODEL.md) describes how these controls fit into a release and operations process. [PostgreSQL practices](POSTGRESQL_PRACTICES.md) cover the role and RLS design in more detail.
