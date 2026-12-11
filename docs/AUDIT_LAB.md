# CFGI Enterprise Audit Lab

CFGI includes a lab with synthetic data for practicing cybersecurity auditing, fraud, IT Risk, and GRC. The company and its findings are part of the exercise. The `2027` seed makes the results reproducible; it does not correspond to the measurement year or a prediction. Scenario dates are fixed in January 2027.

## Run the lab

Generate datasets, evidence, reports, and technical images:

```bash
PYTHONPATH=src python scripts/generate_audit_lab.py
```

Open the corporate dashboard:

```bash
streamlit run dashboard/audit_lab.py
```

Validate the lab:

```bash
PYTHONPATH=src python -m pytest -W error
```

## Audited domains

The dashboard includes Identity & Access, Fraud Investigation, Network Security, Infrastructure & Systems, AI Governance, IT GRC, Third-Party Risk, and Incident Investigation.

Each domain has a CSV dataset, controls or analytical rules, findings, risks, evidence, and a proposed remediation. The lab also generates control assessments, access recertification records, continuity exercises with RTO/RPO observations, and dated remediation actions. Results are written to `data/audit_lab/`, `reports/audit_lab_summary.json`, `reports/audit_lab_executive.md`, `reports/audit_lab_technical.md`, and `reports/audit_lab/assets/`.

The governance records separate **design adequacy** from **operating effectiveness**. They include an owner, an independent reviewer, a test method, a stable evidence reference, review dates, and a follow-up state. Overdue access is held for human review in the fixture; no access is revoked automatically.

## Generated technical images

![Control design and operating effectiveness](../reports/audit_lab/assets/control_effectiveness.png)

![Access recertification status](../reports/audit_lab/assets/access_review_status.png)

![Continuity and remediation follow-up](../reports/audit_lab/assets/continuity_remediation.png)

## Tools represented

Python and SQL run on the synthetic fixtures. Microsoft Sentinel, Splunk, Wireshark, Nmap, Nessus, Power BI, and ServiceNow GRC are represented through queries, commands, evidence states, or synthetic tickets. The dashboard displays `EXECUTED` or `SIMULATED` to distinguish a reproducible test from an integration that would require an authorized environment.

## Exercise limitations

The lab does not initiate connections to networks, Active Directory, VPN, ERP, SIEM, ServiceNow, Power BI, or external databases. It does not use real credentials. No finding is an accusation or an automated decision. Risks require human review, evidence validation, and authorization from the system owner before remediation.
