<div align="center">

# CFGI
### IT GRC audit laboratory with explainable risk review

Control assessments, risk treatment, access recertification, continuity testing, and explainable signals from authorized data.

![License](https://img.shields.io/github/license/bet8920000/CFGI)
![Pull Requests](https://img.shields.io/github/issues-pr/bet8920000/CFGI)
![Issues](https://img.shields.io/github/issues/bet8920000/CFGI)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Data mode](https://img.shields.io/badge/Data%20mode-synthetic-00C853?style=for-the-badge)

</div>

---

CFGI is an IT GRC laboratory for reviewing how controls are designed, how they operate, and how findings move into accountable remediation. It combines synthetic audit records with explainable signals and evidence for human review. It does not certify compliance, determine guilt, or block transactions.

All sample records are synthetic. CFGI does not connect to banks, public agencies, or production systems. A live deployment requires authorization and independent security, privacy, and compliance reviews.

## Technical practice: risk, controls, and compliance

Practice an end-to-end enterprise risk workflow: identify and assess risks, map controls and evidence to applicable obligations, test design and operating effectiveness, assign remediation owners, and verify closure. The practice covers SOX internal-control scenarios, PCI DSS control mapping, FFIEC examination-readiness evidence, RSA Archer-style GRC register workflows, and enterprise risk management (ERM). These are learning scenarios and crosswalks—not certifications, legal interpretations, live RSA Archer integrations, or evidence of compliance. See [Technical practices and controls](docs/TECHNICAL_PRACTICES.md) for the workflow and scope boundaries.

## IT GRC workflow

![IT GRC control lifecycle](docs/assets/it-grc-control-lifecycle.png)

![IT GRC risk and access governance](docs/assets/it-grc-risk-access.png)

![IT GRC resilience and remediation](docs/assets/it-grc-resilience.png)

The IT GRC records and maturity path are explained in [GRC Gap Assessment](docs/GRC_GAP_ASSESSMENT.md) and the [audit lab guide](docs/AUDIT_LAB.md). The [architecture](docs/ARCHITECTURE.md), [PostgreSQL practices](docs/POSTGRESQL_PRACTICES.md), and [operating model](docs/ENTERPRISE_OPERATING_MODEL.md) describe the technical boundaries and the capabilities that still require external operations.

## What's included

- An IT GRC audit lab with control design and operating-effectiveness tests.
- Synthetic access recertification, continuity/RTO-RPO, risk, evidence, and remediation registers.
- A reproducible pipeline with 10,000 synthetic events and explainable deterministic rules.
- A dashboard that connects findings to owners, reviewers, due dates, and verification evidence.
- SQL schemas, role-based access controls, and automated tests.

The lab uses a synthetic company and results generated for the exercise. It does not describe incidents at a real company. The `2027` seed reproduces the same results. It does not indicate the measurement year or a prediction.

## IT GRC review cycle

The lab starts with a control or risk record and follows it through evidence, review, treatment, and verification. A control can have an adequate design and still fail in operation, so CFGI records those assessments separately. Overdue access reviews are held for human review, recovery exercises record observed RTO and RPO, and remediation actions include an owner, target date, reviewer, and closure test.

All examples remain synthetic and reproducible. The generated registers are written under `data/audit_lab/` and the executive and technical summaries under `reports/`.

## Run CFGI

Install the development and test dependencies:

```bash
python3 -m pip install -e '.[runtime,test]'
```

Run the IT GRC lab and open its dashboard:

```bash
PYTHONPATH=src python scripts/generate_audit_lab.py
streamlit run dashboard/audit_lab.py
```

Run the explainable detection demo separately:

```bash
PYTHONPATH=src python3 scripts/run_demo.py
streamlit run dashboard/app.py
```

Run the tests with:

```bash
PYTHONPATH=src python -m pytest -W error
```

The [verification guide](docs/VERIFICATION.md) explains which tests run locally and which require an authorized PostgreSQL instance.

## Structure

- `src/`: processing, validation, detection rules, and GRC lab records.
- `sql/`: schema, policies, functions, and validators.
- `dashboard/`: Streamlit interfaces.
- `data/`: synthetic data.
- `docs/`: architecture, privacy, security, and operations.
- `reports/`: metrics and lab results.

## Security and responsible use

Use CFGI only with authorized data, and have a person review each signal, control result, and remediation action before it informs a decision. Keep credentials and personal information out of the repository. Before connecting CFGI to a live system, get the system owner's approval and arrange an independent security and privacy review. See [Responsible Use](docs/RESPONSIBLE_USE.md) and [Security](SECURITY.md) for the project's requirements.

## Documentation

- [GRC gap assessment and operating records](docs/GRC_GAP_ASSESSMENT.md)
- [Audit lab and synthetic review records](docs/AUDIT_LAB.md)
- [Architecture and data model](docs/ARCHITECTURE.md)
- [Security and technical controls](docs/TECHNICAL_PRACTICES.md)
- [Data dictionary](docs/DATA_DICTIONARY.md)
- [Synthetic scenarios](docs/SCENARIOS.md)
- [Tests](docs/TESTING.md)
- [Privacy](docs/PRIVACY.md)
- [Threats and mitigations](docs/THREAT_MODEL.md)
- [Repository audit report](docs/CFGI_AUDIT_REPORT.md)
- [Portfolio technical assessment](docs/PORTFOLIO_EVALUATION.md)
- [Change history](CHANGELOG.md)

## License

CFGI is distributed under Apache-2.0. The license does not replace a legal, security, or privacy assessment. See [LICENSE](LICENSE).
