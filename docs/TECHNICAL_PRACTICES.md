# Technical practices and controls

CFGI combines explainable fraud indicators with database controls and a reviewable delivery process. The diagram separates controls already present in the repository from controls that still need implementation or an authorized runtime environment.

![Technical practices and controls in CFGI](assets/technical-practices-solutions.png)

## Risk, controls, compliance, and ERM practice

Use the synthetic audit lab to rehearse a controlled, evidence-based review cycle. The exercise is suitable for learning and portfolio demonstration; it does not provide an audit opinion or establish compliance.

1. **Set scope and accountability.** Record the business process, system, legal entity, assessment period, control owner, independent reviewer, and approved data sources. Define the relevant risks and risk appetite with the accountable organization; do not infer scope from a framework name alone.
2. **Assess enterprise risk.** Record risk event, cause, impact, likelihood, inherent exposure, existing mitigations, residual exposure, owner, treatment choice, and review date. Document rating criteria and assumptions; a score is a prioritization aid, not a probability or compliance result.
3. **Map requirements to controls.** Create a traceable crosswalk from scoped obligations to control objectives, control activities, owners, evidence requests, and test procedures. SOX scenarios can focus on financial-reporting controls and change/access governance; PCI DSS scenarios on in-scope cardholder-data environments and applicable security requirements; FFIEC scenarios on relevant examination guidance and supervisory expectations. Validate applicability and the current authoritative requirements with qualified control owners and counsel.
4. **Test design and operation separately.** For each control, record population, sample method, period, procedure, evidence reference, exception, reviewer, conclusion, and retest criteria. Distinguish a design weakness from an operating failure, and label missing evidence as not tested rather than automatically treating it as proof of failure or success.
5. **Track issues to verified closure.** Assign each finding a risk link, accountable owner, priority, due date, interim safeguard, remediation evidence, independent verifier, and closure test. Keep the original observation and closure trail; do not silently overwrite exceptions.
6. **Report through governance.** Roll up risk and control status by business owner and obligation, disclose assumptions and overdue actions, and obtain formal risk acceptance from an authorized approver. Escalate material unresolved issues through the organization's governance process.

### RSA Archer-style workflow

The lab's synthetic registers illustrate the records and traceability commonly needed in a GRC workflow: risks, control assessments, access reviews, evidence, findings, owners, due dates, and remediation actions. They can be used to practice how such records might be organized in a configured RSA Archer environment. CFGI does not connect to, configure, or exchange data with RSA Archer; no platform integration is implemented. Any real workflow requires an approved system of record, access model, retention schedule, and data-owner authorization.

### Framework and regulatory boundaries

SOX, PCI DSS, and FFIEC are not interchangeable control catalogs. Applicability depends on the organization, system boundary, role, jurisdiction, and current authoritative requirements. A crosswalk is a review aid, not a legal interpretation, certification, examination result, or assertion that one control satisfies every framework. Use authorized synthetic or de-identified test data in this repository; a production deployment requires separate legal, privacy, security, and control-owner review.

## Data and detection

The pipeline validates and normalizes incoming records before applying deterministic rules. Each signal carries supporting evidence for human review. Synthetic-only handling is the default project policy, but the current ingestion path does not enforce every privacy and authorization requirement; production use needs a separate acceptance gate. Rejected transactions are excluded from detection windows and baselines; each event remains subject to the documented eligibility rules.

## Database controls

The SQL migrations define least-privilege roles, row-level security, and append-only audit events. Auditor SELECT access is explicitly controlled by RLS policies. The repository includes verification scripts, but these database controls still need integration tests against an authorized PostgreSQL instance. A grant alone does not bypass row-level security; access must be allowed by both privileges and policies.

## Delivery and operations

The CI workflow runs code and dependency checks. SQL changes are versioned and include verification and rollback scripts. Tenant isolation, encrypted backup operations, tested restores, and operational incident runbooks remain deployment work rather than completed repository features.

The [enterprise operating model](ENTERPRISE_OPERATING_MODEL.md) describes how these controls fit into a release and operations process. [PostgreSQL practices](POSTGRESQL_PRACTICES.md) cover the role and RLS design in more detail.
