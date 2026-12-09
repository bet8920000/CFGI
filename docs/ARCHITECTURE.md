# CFGI Architecture

## Scope

CFGI is an experimental, synthetic-data-first platform for explainable fraud indicators. It processes authorized records, produces evidence-backed signals and routes cases to human review. It is not a criminality classifier, official investigation system or banking product.

## Runtime flow

```text
CSV/API input
    -> ingestion.py
    -> validate_and_normalize()
    -> detection.py (canonical engine)
    -> rule signals + evidence JSON
    -> evaluation.py
    -> reports/metrics.json
    -> dashboard/app.py
```

The PostgreSQL path preserves the same separation: dataset gate, normalized events, versioned rules, risk signals, cases, evidence and append-only audit records.

`src/cfgi_detection/rules.py` is a compatibility facade for typed `Event`/`Signal` callers. It adapts those objects to the canonical pandas contract and delegates to `cfgi.detection`; it does not implement a second rule engine or use alternate rule identifiers.

![CFGI architecture](assets/cfgi-architecture.png)

PostgreSQL hardening practices, application order and rollback are documented in [`docs/POSTGRESQL_PRACTICES.md`](POSTGRESQL_PRACTICES.md). The database controls are shown in [`docs/assets/postgresql-controls.png`](assets/postgresql-controls.png).

## Entity relationship diagram

```mermaid
erDiagram
    datasets ||--o{ fraud_events : contains
    detection_rules ||--o{ risk_signals : produces
    fraud_events ||--o{ risk_signals : supports
    fraud_cases ||--o{ evidence : has
    risk_signals ||--o{ evidence : explains
    fraud_cases ||--o{ audit_events : records

    datasets {
      uuid dataset_id PK
      text classification
      text authorization_ref
      text status
      date retention_until
    }
    fraud_events {
      uuid event_id PK
      uuid source_dataset_id FK
      text account_token
      timestamptz event_time
      numeric amount
    }
    detection_rules {
      text rule_id PK
      text rule_version
      numeric threshold
      text detection_window
    }
    risk_signals {
      uuid signal_id PK
      text rule_id FK
      uuid event_id FK
      integer score
      jsonb evidence
    }
    fraud_cases {
      uuid case_id PK
      text account_token
      integer risk_score
      text risk_band
      text status
    }
    evidence {
      uuid evidence_id PK
      uuid case_id FK
      uuid signal_id FK
      text checksum
      jsonb payload
    }
    audit_events {
      uuid audit_id PK
      text action
      text resource_id
      uuid correlation_id
      jsonb metadata
    }
```

## Trust boundaries

The ingestion boundary is untrusted until dataset metadata passes the authorization and classification gate. The application role does not receive audit update/delete privileges. Analysts receive read access through the auditor role. Real deployments require tenant isolation, a secret manager, encrypted transport and an independent PostgreSQL integration test.

## Residual risks

A database superuser or infrastructure administrator can bypass application-level policies. CFGI therefore treats append-only triggers and RLS as defensive controls, not cryptographic tamper-proofing. Production deployments require database activity monitoring, restricted administrator access, backups with integrity verification and a separate evidence-retention design.
