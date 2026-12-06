# Data Dictionary

All public demo values are synthetic and must remain marked `is_simulated=true`.

## Synthetic event fields

| Field | Type | Constraint / meaning |
|---|---|---|
| `event_id` | string / UUID in SQL | Unique idempotency key. |
| `transaction_id` | string | Synthetic transaction reference. |
| `timestamp` | UTC timestamp | Event time; invalid timestamps are rejected. |
| `amount` | decimal | Non-negative transaction amount. |
| `user_id` | token | Synthetic subject token; not a real identity. |
| `device_id` | token | Synthetic device token. |
| `transaction_status` | enum-like text | Approved or rejected input state. |
| `risk_label` | integer | Synthetic ground truth: `0` normal, `1` simulated anomaly. |
| `merchant_id` | token | Synthetic merchant reference. |
| `scenario` | enum-like text | Scenario used by the generator. |
| `is_simulated` | boolean | Must be `true` for the public demo. |

## Signal fields

`rule_id` identifies the deterministic rule. `rule_version` identifies the implementation version. `threshold` and `detection_window` make the decision reproducible. `evidence` contains structured, synthetic facts that caused the signal. `score` is a documented weight, not a calibrated probability. `human_review_required` remains true.

## Dataset governance fields

`classification`, `authorization_ref`, `purpose`, `legal_basis_review_ref`, `retention_until`, `schema_version` and `checksum` are mandatory governance metadata. Unclassified data must not enter the analytical pipeline.

## Audit fields

`audit_id` is immutable. `actor_id`, `action`, `resource_type`, `resource_id`, `result`, `correlation_id`, `metadata` and `created_at` are required for reconstruction. Corrections are new audit events; existing rows are not edited.
