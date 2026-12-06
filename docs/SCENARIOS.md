# Synthetic Scenario Lab

The scenario lab uses fictional identifiers only. Each scenario is a test hypothesis, not a real incident.

| Scenario | Synthetic input | Detection condition | Expected signal | Obtained in current pipeline | Limitation / false positive |
|---|---|---|---|---|---|
| Transaction velocity | Five or more approved events for one synthetic user in five minutes | Rolling count >= 5 | `VELOCITY_005` | Implemented; covered by tests and `metrics.json`. | Legitimate batch activity or retries can trigger it. |
| Duplicate payment | Same synthetic user, merchant and amount repeated | Repeated key count >= 2 | `REPEATED_003` | Implemented; covered by tests and `metrics.json`. | Retries, refunds and recurring payments may be legitimate. |
| Unusual amount / billing | Synthetic amount above configured threshold | Amount >= 10,000 | `AMOUNT_SPIKE_001` | Implemented; covered by tests and `metrics.json`. | High-value legitimate invoices and seasonality. |
| Device change | Four or more synthetic devices for one user | Distinct-device threshold | `DEVICE_CHANGE_002` | Implemented; covered by tests and `metrics.json`. | Travel, shared workstations or VPN changes. |
| Behavioral deviation | Synthetic user baseline followed by a large amount shift | Amount > median baseline x 10 | `BEHAVIOR_SHIFT_004` | Implemented; covered by tests and `metrics.json`. | New business activity and sparse history. |
| BEC / payment instruction change | Simulated beneficiary or instruction field changes | **Not yet implemented in runtime rules** | Planned `BENEFICIARY_CHANGE_006` | Not implemented; excluded from metrics. | Requires additional synthetic fields and a reviewed business rule. |
| Inconsistent records | Conflicting synthetic status, timestamp or transaction references | **Validation layer only; no dedicated rule yet** | Planned `DATA_INCONSISTENCY_007` | Partial: validation rejects malformed rows; no dedicated signal. | Requires domain-specific reconciliation rules. |
| Out-of-pattern operations | Synthetic channel/country/beneficiary combination outside baseline | **Not yet implemented in runtime rules** | Planned `CONTEXT_SHIFT_008` | Not implemented; excluded from metrics. | High risk of false positives without context and history. |

## Evidence contract

Every implemented signal includes a rule ID, score, threshold, evidence payload, generated timestamp and human-review flag. Planned scenarios are deliberately labeled as not implemented; they are not included in current performance metrics.

## Reproduction

```bash
python3 -m pip install -e '.[runtime,test]'
PYTHONPATH=src python3 scripts/run_demo.py
cat reports/metrics.json
```
