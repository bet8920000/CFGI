# CFGI GRC gap assessment

CFGI already connects synthetic events, explainable signals, evidence, human review, SQL controls, and an audit lab. The lab also contains an initial control matrix, risk register, access indicators, infrastructure findings, incidents, and vendor reviews.

The missing piece was the review cycle around those records. A control status such as `PARTIAL` did not say whether the control was poorly designed, inconsistently operated, or simply missing evidence. A risk had an owner and treatment, but no dated action with a verification method. Access findings and backup findings were visible, but their review and retest steps were not represented as records.

## Comparison and design decisions

| Practice area | Existing CFGI coverage | Gap found | Change made |
|---|---|---|---|
| Policies and procedures | Documentation describes change, security, and operating boundaries | No synthetic lifecycle record for review ownership | Control assessments now include owner, reviewer, method, test date, next due date, and evidence quality |
| Control assessment | GRC matrix has PASS, PARTIAL, and FAIL | Design adequacy and operating effectiveness were combined | Each control receives both dimensions and a follow-up state |
| Risk register | Risks include score, owner, treatment, and status | Treatment was not tracked as an accountable action | Remediation actions add priority, target date, reviewer, update date, and closure test |
| Access governance | Identity fixture has MFA, privilege, and overdue status | No recertification decision or entitlement evidence | Access review records distinguish retain from hold-pending-review |
| Continuity and recovery | Infrastructure fixture has backup age and DR environments | No observed RTO/RPO or recovery witness | Continuity tests record a scenario, targets, observed results, evidence, and retest work |
| Assurance and audit | Evidence is labeled `EXECUTED` or `SIMULATED` | Evidence did not always connect to a control test | New records use stable evidence references and preserve the synthetic boundary |
| Metrics and maturity | KPIs covered posture and open risks | No measure for design, operation, access review, or recovery testing | Five governance KPIs/KRIs are generated from the new records |

These changes keep CFGI as an explainable analysis and audit laboratory. They do not turn it into an automated compliance certification system, and they do not claim that an external GRC product, SIEM, identity provider, or backup platform was queried.

## Operating interpretation

A control can pass a design review and still fail in operation. CFGI keeps those questions separate. A failed or partial result produces a follow-up state, but closure remains dependent on evidence and a human reviewer.

Access review records use a hold decision for overdue recertifications. This models a governance checkpoint without revoking access automatically. Continuity records compare target and observed recovery times. A failed exercise becomes a concrete retest action rather than a generic availability warning.

The generated records are written to `data/audit_lab/` and are reproducible with the existing seed. The PostgreSQL extension in `sql/004_governance_risk_controls.sql` provides corresponding tables, checks, indexes, RLS, and auditor read access. Applying that migration still requires an authorized isolated PostgreSQL environment.

## Maturity path

1. **Baseline:** maintain control owners, review dates, evidence references, and risk treatments.
2. **Repeatable:** enforce due-date reports, evidence completeness checks, and retest queues.
3. **Measured:** trend operating effectiveness, overdue access reviews, recovery results, and action aging.
4. **Integrated:** connect approved identity, ticketing, backup, and GRC systems only after authorization, tenant isolation, and independent security review.

The lab implements the baseline and a reproducible part of the repeatable stage. The later stages remain operating capabilities outside this repository.
