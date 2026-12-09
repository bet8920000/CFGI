# Privacy and GRC Matrix

Source review date: 2026-12-06. This matrix is a technical portfolio artifact, not legal advice or a compliance certification. Applicability depends on the organization, data, purpose, location, contracts and sector.

| Area | Costa Rica / PRODHAB | EU GDPR | OWASP / NIST / ISO | CFGI control |
|---|---|---|---|---|
| Purpose and lawful basis | Ley 8968 requires defined, explicit and legitimate purposes and compatible further processing. [1] | GDPR principles include purpose limitation, lawfulness, fairness and transparency. [3] | NIST PF is voluntary; ISO 27001 is a voluntary ISMS standard. [5] [6] | Dataset gate requires `purpose` and legal-review reference; default mode is synthetic. |
| Minimization and accuracy | Ley 8968 requires data adequate, relevant, current, true and exact for the purpose. [1] | GDPR includes minimization, accuracy and storage limitation. [3] | NIST provides risk-management guidance, not a legal obligation. [5] | Normalization, validation, restricted fields and synthetic tokens. |
| Retention and deletion | Ley 8968 addresses deletion when data are no longer pertinent/necessary and contains retention rules subject to exceptions. [1] | GDPR includes storage limitation and rights such as erasure, subject to conditions. [3] | ISO 27002 offers control guidance; it is not a standalone certification scheme. [6] | `retention_until`, retirement status and explicit rollback/retention documentation. |
| Access and confidentiality | Ley 8968 and its regulation include confidentiality and access rights. [1] [2] | GDPR requires appropriate security and recognizes access rights. [3] | OWASP recommends deny-by-default, least privilege, parametrized queries and secrets controls. [4] | RLS, least privilege, secret scanning, no public sensitive data and auditor role. |
| Traceability | PRODHAB is the competent Costa Rican authority described in its official materials. [2] | GDPR accountability and supervisory authority mechanisms depend on scope. [3] | NIST CSF and ISO 27001 support governance and risk evidence. [5] [6] | Append-only audit events, correlation IDs, checksums and versioned rules. |
| Human oversight | Automated decision obligations depend on the applicable legal framework and use case. [3] | GDPR addresses automated decision-making and profiling rights in relevant cases. [3] | OWASP/NIST/ISO provide risk controls, not a universal legal rule for CFGI. [4] [5] [6] | Scores are indicators only; cases require human review; no irreversible action. |
| Security incidents | Duties depend on the applicable Costa Rican rule, contract and scenario; a 2024 proposal was not treated as current law. [1] [2] | GDPR has breach-notification obligations in applicable cases. [3] | OWASP, NIST and ISO provide technical/governance practices, not universal law. [4] [5] [6] | Incident response policy, logs, Gitleaks, CodeQL, Bandit and documented residual risk. |
| Transfers / external services | Must be assessed for the specific Costa Rican use case and contract. [1] [2] | GDPR has transfer mechanisms and conditions in relevant cases. [3] | NIST/ISO are not transfer authorizations. [5] [6] | External connectors disabled by default; no real data in public sample datasets. |

## Classification rules

`LEGAL_OBLIGATION` is used only for duties identified in an applicable legal or regulatory source. `VOLUNTARY_STANDARD` covers frameworks or standards such as ISO/IEC 27001 and NIST Privacy Framework where the source describes them as voluntary. `TECHNICAL_GUIDANCE` covers OWASP, NIST implementation guidance and ISO/IEC 27002 controls. These categories must not be converted into claims that CFGI is legally compliant.

## Sources

[1]: https://www.sutel.go.cr/sites/default/files/normativas/ley_proteccion_de_la_persona_frente_al_tratamiento_de_sus_ley_8968.pdf "Costa Rica Ley 8968"
[2]: https://www.prodhab.go.cr/acercade/normativa/ "Official PRODHAB regulations"
[3]: https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng "General Data Protection Regulation"
[4]: https://owasp.org/projects/top-ten "OWASP Top 10"
[5]: https://www.nist.gov/privacy-framework/privacy-framework "NIST Privacy Framework"
[6]: https://www.iso.org/standard/27001 "ISO/IEC 27001 official standard page"
