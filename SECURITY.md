# Security Policy

## Scope

This repository is intended for development, testing, and demonstrations using synthetic or authorized data. Access to private systems, banking, tax, or government databases is not authorized without a documented legal and contractual framework.

## Responsible Disclosure

Do not publish vulnerabilities, credentials, dumps, or personal data in issues or pull requests. Report them privately to the repository owner with:

- affected version or commit;
- minimal reproduction steps using no real data;
- technical impact;
- sanitized evidence;
- suggested mitigation.

## Minimum Controls Before Deployment

- threat model review;
- SAST, dependency scan, and secret scan in CI;
- credential rotation;
- MFA and branch protection with the Git provider;
- encrypted backups and a restoration test;
- RLS and least privilege in PostgreSQL;
- centralized, immutable logs;
- abuse testing and export validation;
- legal and privacy review for any real data.

## Incident Response

1. Revoke or rotate compromised secrets.
2. Preserve logs and `correlation_id`.
3. Contain the affected component.
4. Assess exposure and retention.
5. Remediate, test, and document.
6. Notify the relevant parties according to the applicable framework.
