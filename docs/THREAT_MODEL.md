# Threat Model

## Assets

- datasets and authorization metadata;
- pseudonymous tokens;
- rules, thresholds, and versions;
- signals, cases, and decisions;
- audit log;
- infrastructure credentials.

## Threats and controls

| Threat | Control |
|---|---|
| Unauthorized dataset | Ingestion gate and required classification |
| Data exfiltration | Row-level security, least privilege, encryption, and export restrictions |
| Secrets committed to Git | Gitleaks, `.gitignore`, and a secrets manager |
| Evidence tampering | Append-only audit log and hash/checksum |
| Event replay | Idempotency key and unique constraint |
| False-positive spike | Metrics, drift monitoring, and human review |
| Score misuse | Non-conclusive language and no irreversible actions |
| Compromised dependency | Dependency review, lockfiles, and SBOM |
| Unsafe SQL | Parameterized queries, linting, and CI deny-list |

## Out of scope

- investigating individuals;
- accessing restricted sources;
- replacing an investigator, lawyer, or authority;
- issuing irreversible automated decisions.
