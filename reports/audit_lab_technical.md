# Technical report — CFGI Enterprise Audit Lab

## Evidence and execution

The test scenario uses dates from January 2027 and can be reproduced with `seed=2027`. The seed is not a measurement year or a forecast. Python generated the fixtures and calculated the indicators. SQL represents the repository’s PostgreSQL controls. Nmap, Nessus, Wireshark, Sentinel, Splunk, Power BI, and ServiceNow GRC are shown as simulated integrations, not tools run against live infrastructure.

## Findings by domain

- **Identity & Access:** MFA disabled for active users (HIGH, score 20). Remediation: Enable MFA and block legacy authentication. Evidence: SYNTHETIC_EVIDENCE.
- **Identity & Access:** Privileged access review overdue (HIGH, score 15). Remediation: Perform quarterly privileged access recertification. Evidence: SYNTHETIC_EVIDENCE.
- **Fraud Investigation:** Duplicate invoice candidate (HIGH, score 15). Remediation: Place payment hold and perform 3-way match. Evidence: SYNTHETIC_EVIDENCE.
- **Network Security:** Critical asset not segmented (CRITICAL, score 20). Remediation: Isolate production and restrict RDP. Evidence: SYNTHETIC_EVIDENCE.
- **Infrastructure & Systems:** Restore evidence absent (HIGH, score 15). Remediation: Run encrypted backup restore test. Evidence: SYNTHETIC_EVIDENCE.
- **AI Governance:** Shadow AI with restricted data (HIGH, score 16). Remediation: Register use case and enforce DLP. Evidence: SYNTHETIC_EVIDENCE.
- **IT GRC:** Supplier control evidence missing (HIGH, score 12). Remediation: Obtain assurance report and remediation plan. Evidence: SYNTHETIC_EVIDENCE.
- **Third-Party Risk:** External vendor access without MFA (CRITICAL, score 20). Remediation: Disable access until MFA is verified. Evidence: SYNTHETIC_EVIDENCE.
- **Incident Investigation:** EDR telemetry gap during incident (MEDIUM, score 12). Remediation: Create monitoring alert and coverage SLO. Evidence: SYNTHETIC_EVIDENCE.

## Control assessment trace

- **GRC-001:** design=ADEQUATE; operation=EFFECTIVE; reviewer=reviewer_security; evidence=SUFFICIENT.
- **GRC-002:** design=PARTIAL; operation=PARTIALLY_EFFECTIVE; reviewer=reviewer_identity; evidence=LIMITED.
- **GRC-003:** design=ADEQUATE; operation=EFFECTIVE; reviewer=reviewer_change; evidence=SUFFICIENT.
- **GRC-004:** design=PARTIAL; operation=INEFFECTIVE; reviewer=reviewer_resilience; evidence=MISSING.
- **GRC-005:** design=ADEQUATE; operation=PARTIALLY_EFFECTIVE; reviewer=reviewer_monitoring; evidence=LIMITED.
- **GRC-006:** design=PARTIAL; operation=PARTIALLY_EFFECTIVE; reviewer=reviewer_governance; evidence=LIMITED.
- **GRC-007:** design=PARTIAL; operation=INEFFECTIVE; reviewer=reviewer_third_party; evidence=MISSING.
- **GRC-008:** design=PARTIAL; operation=PARTIALLY_EFFECTIVE; reviewer=reviewer_ai; evidence=LIMITED.

## Evidence handling

Each artifact is labeled `EXECUTED` or `SIMULATED`. No row is presented as evidence from a real network, identity provider, ERP, SIEM, or database.
