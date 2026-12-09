# Contributing

## Before opening a PR

- Do not include secrets or real data.
- Add positive and negative tests.
- Document migrations and rollback.
- Version rules, thresholds, and evidence.
- Run the local checks.
- Update the documentation and threat model if the data flow changes.

## Approval criteria

- CI is green.
- Security review for changes to ingestion, SQL, authentication, or export.
- External access is not enabled by default.
- Human review is mandatory for cases.
- Indicators are not presented as proven facts.
