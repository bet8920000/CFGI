# Technical Report — CFGI Enterprise Audit Lab

## Evidence and Execution

The test scenario uses dates in January 2027 and is reproducible with `seed=2027`. The seed does not indicate the measurement year or a forecast. Python generated the fixtures and calculated the indicators. SQL represents the PostgreSQL controls in the repository. Nmap, Nessus, Wireshark, Sentinel, Splunk, Power BI, and ServiceNow GRC are shown as simulated integrations, not as commands executed against real infrastructure.

## Findings by Domain

- **Identity & Access:** MFA disabled for active users (HIGH, score 20). Remediation: Enable MFA and block legacy authentication. Evidence: SYNTHETIC_EVIDENCE.
- **Identity & Access:** Privileged access review overdue (HIGH, score 15). Remediation: Perform quarterly privileged access recertification. Evidence: SYNTHETIC_EVIDENCE.
- **Fraud Investigation:** Duplicate invoice candidate (HIGH, score 15). Remediation: Place payment hold and perform 3-way match. Evidence: SYNTHETIC_EVIDENCE.
- **Network Security:** Critical asset not segmented (CRITICAL, score 20). Remediation: Isolate production and restrict RDP. Evidence: SYNTHETIC_EVIDENCE.
- **Infrastructure & Systems:** Restore evidence absent (HIGH, score 15). Remediation: Run encrypted backup restore test. Evidence: SYNTHETIC_EVIDENCE.
- **AI Governance:** Shadow AI with restricted data (HIGH, score 16). Remediation: Register use case and enforce DLP. Evidence: SYNTHETIC_EVIDENCE.
- **IT GRC:** Supplier control evidence missing (HIGH, score 12). Remediation: Obtain assurance report and remediation plan. Evidence: SYNTHETIC_EVIDENCE.
- **Third-Party Risk:** External vendor access without MFA (CRITICAL, score 20). Remediation: Disable access until MFA is verified. Evidence: SYNTHETIC_EVIDENCE.
- **Incident Investigation:** EDR telemetry gap during incident (MEDIUM, score 12). Remediation: Create monitoring alert and coverage SLO. Evidence: SYNTHETIC_EVIDENCE.

## Evidence Rules

Each artifact is stored with the status `EXECUTED` or `SIMULATED`. No row is presented as evidence from a real network, identity, ERP, SIEM, or database.
