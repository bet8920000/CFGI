# Data Dictionary

All public sample values are synthetic and must remain marked `is_simulated=true`. The generator uses tokens such as `usuario_anonimo_0001`, `dispositivo_anonimo_0001_01` and `comercio_sintetico_0001`. These are not names, identity numbers or real account references.

## Synthetic event fields

| Field | Type | Constraint / meaning |
|---|---|---|
| `event_id` | string / UUID in SQL | Unique idempotency key. |
| `transaction_id` | string | Synthetic transaction reference. |
| `timestamp` | UTC timestamp | Event time; invalid timestamps are rejected. |
| `amount` | decimal | Non-negative transaction amount. |
| `user_id` | token | Anonymous synthetic token; never a name, identity number, email, phone or account number. |
| `device_id` | token | Anonymous synthetic device token; never a serial number tied to a real device. |
| `transaction_status` | enum-like text | Approved or rejected input state. |
| `risk_label` | integer | Synthetic ground truth: `0` normal, `1` simulated anomaly. |
| `merchant_id` | token | Synthetic merchant reference; never a real company, tax ID or bank reference. |
| `scenario` | enum-like text | Scenario used by the generator. |
| `is_simulated` | boolean | Must be `true` for public sample data. |

## Signal fields

`rule_id` identifies the deterministic rule. `rule_version` identifies the implementation version. `threshold` and `detection_window` make the decision reproducible. `evidence` contains structured, synthetic facts that caused the signal. `score` is a documented weight, not a calibrated probability. `human_review_required` remains true.

## Dataset governance fields

`classification`, `authorization_ref`, `purpose`, `legal_basis_review_ref`, `retention_until`, `schema_version` and `checksum` are mandatory governance metadata. Unclassified data must not enter the analytical pipeline.

## Audit fields

`audit_id` is immutable. `actor_id`, `action`, `resource_type`, `resource_id`, `result`, `correlation_id`, `metadata` and `created_at` are required for reconstruction. Corrections are new audit events; existing rows are not edited.
