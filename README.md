<div align="center">

# CFGI
### Explainable analysis of fraud and audit indicators

Explainable signals from authorized data, with traceability and human review.

![License](https://img.shields.io/github/license/bet8920000/CFGI)
![Pull Requests](https://img.shields.io/github/issues-pr/bet8920000/CFGI)
![Issues](https://img.shields.io/github/issues/bet8920000/CFGI)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Data mode](https://img.shields.io/badge/Data%20mode-synthetic-00C853?style=for-the-badge)

</div>

---

CFGI is an experimental project for finding patterns in authorized data that deserve a closer look. It creates explainable signals and evidence-backed cases for human review. It does not determine guilt or block transactions.

All sample records are synthetic. CFGI does not connect to banks, public agencies, or production systems. A live deployment requires authorization and independent security, privacy, and compliance reviews.

## How it works

```mermaid
flowchart TD
    A[Authorized data] --> B{Validation and classification}
    B -->|Does not meet criteria| C[Rejection recorded]
    B -->|Meets criteria| D[Rules and indicators]
    D --> E[(PostgreSQL and audit log)]
    D --> F[Case with evidence]
    F --> G[Human review]
```

![CFGI architecture](docs/assets/cfgi-architecture.png)

![Technical practices and controls](docs/assets/technical-practices-solutions.png)

The design and PostgreSQL controls are explained in [Architecture](docs/ARCHITECTURE.md) and [PostgreSQL Practices](docs/POSTGRESQL_PRACTICES.md). The [operating model](docs/ENTERPRISE_OPERATING_MODEL.md) separates what the repository already implements from what requires external infrastructure or operations.

## What's included

- A reproducible pipeline with 10,000 synthetic events and deterministic rules.
- Evidence linked to each signal and results labeled as synthetic.
- An analysis dashboard and an educational audit lab with control testing, access recertification, continuity exercises, and remediation tracking.
- SQL schemas, role-based access controls, and automated tests.

The lab uses a company and results generated for the exercise; it does not describe incidents at a real company. The `2027` seed reproduces the same results. It does not indicate the measurement year or a prediction. See the [lab guide](docs/AUDIT_LAB.md).

## Fraud and enterprise risk toward 2027

PwC's 2027 Global Digital Trust Insights survey gathered responses from 3,934 business and technology leaders between May and July 2026. In financial services, respondents rank AI-assisted threat and fraud detection among their defense priorities and report gaps in protecting AI systems. [PwC: 2027 cybersecurity outlook for financial services](https://www.pwc.com/us/en/services/consulting/cybersecurity-data-tech-risk/library/global-digital-trust-insights-financial-services.html)

Entrust's 2027 report analyzes identity verification data collected between September 2025 and September 2026. The company reports increases in deepfakes, injection attacks, and social engineering techniques within the services covered by its product. [Entrust: 2027 identity fraud report](https://www.entrust.com/company/newsroom/2027-identity-fraud-report)

For documented investigations and corporate fraud examples, see [FinCEN's case collection](https://www.fincen.gov/case-examples) and [ACFE's case studies](https://www.acfe.com/fraud-resources/case-studies). These cases are separate from CFGI's synthetic datasets.

## Try it

Install the development and test dependencies:

```bash
python3 -m pip install -e '.[runtime,test]'
```

Generate the synthetic dataset and run the pipeline:

```bash
PYTHONPATH=src python3 scripts/run_demo.py
```

Results are saved in `data/synthetic/cfgi_events.csv` and `reports/metrics.json`. To open the dashboard:

```bash
streamlit run dashboard/app.py
```

To run the lab:

```bash
PYTHONPATH=src python scripts/generate_audit_lab.py
streamlit run dashboard/audit_lab.py
```

Run the tests with:

```bash
PYTHONPATH=src pytest -W error
```

The [verification guide](docs/VERIFICATION.md) explains which tests run locally and which require an authorized PostgreSQL instance.

## Structure

- `src/`: processing, validation, and analysis rules.
- `sql/`: schema, policies, functions, and validators.
- `dashboard/`: Streamlit interfaces.
- `data/`: synthetic data.
- `docs/`: architecture, privacy, security, and operations.
- `reports/`: metrics and lab results.

## Security and responsible use

Use CFGI only with authorized data, and have a person review each signal before it informs a decision. Keep credentials and personal information out of the repository. Before connecting CFGI to a live system, get the system owner's approval and arrange an independent security and privacy review. See [Responsible Use](docs/RESPONSIBLE_USE.md) and [Security](SECURITY.md) for the project's requirements.

## Documentation

- [Architecture and data model](docs/ARCHITECTURE.md)
- [Technical practices and controls](docs/TECHNICAL_PRACTICES.md)
- [Data dictionary](docs/DATA_DICTIONARY.md)
- [Synthetic scenarios](docs/SCENARIOS.md)
- [GRC gap assessment and operating records](docs/GRC_GAP_ASSESSMENT.md)
- [Tests](docs/TESTING.md)
- [Privacy](docs/PRIVACY.md)
- [Threats and mitigations](docs/THREAT_MODEL.md)
- [Repository audit report](docs/CFGI_AUDIT_REPORT.md)
- [Portfolio technical assessment](docs/PORTFOLIO_EVALUATION.md)
- [Change history](CHANGELOG.md)

## License

CFGI is distributed under Apache-2.0. The license does not replace a legal, security, or privacy assessment. See [LICENSE](LICENSE).
