# Responsible Use

CFGI produces indicators, not verdicts. Every signal requires human review and traceable evidence.

## Prohibited

- accessing private data without authorization;
- including names of individuals, national ID numbers, passports, phone numbers, email addresses, physical addresses, accounts, cards, IBANs, tax identifiers, or any data that could identify an individual;
- using stolen credentials or leaked databases;
- identifying individuals behind anonymized data;
- automatically blocking, sanctioning, firing, or reporting anyone;
- inferring guilt from a score;
- sending sensitive data to unapproved external services;
- publishing personal, financial, or tax data.

## Production Requirements

- authorization from the data owner;
- documented purpose and legal basis;
- classification and minimization;
- security and privacy assessment;
- defined retention and deletion;
- RBAC, encryption, and auditing;
- testing of precision, recall, FPR/FNR, and bias;
- an appeal process and human review;
- professional assessment of Ley 8968 and other applicable obligations.

If a use case cannot be implemented legally with the available data, it must be disabled.

## Test identifiers

Test data must use tokens such as `usuario_anonimo_0001`, `dispositivo_anonimo_0001_01`, and `comercio_sintetico_0001`. Avoid placeholder identities that could be mistaken for real people, as well as values formatted like national ID numbers, phone numbers, email addresses, bank accounts, or tax identifiers. Set `is_simulated=true` on every record.
