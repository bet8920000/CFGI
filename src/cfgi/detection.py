from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import timedelta

import pandas as pd


@dataclass(frozen=True)
class RuleDefinition:
    rule_id: str
    rule_version: str
    description: str
    threshold: float
    detection_window: str
    severity: str


RULES = {
    "VELOCITY_005": RuleDefinition("VELOCITY_005", "1.0.0", "Five or more approved events per user in five minutes", 5, "5m", "HIGH"),
    "AMOUNT_SPIKE_001": RuleDefinition("AMOUNT_SPIKE_001", "1.0.0", "Transaction amount at or above configured threshold", 10000, "event", "HIGH"),
    "REPEATED_003": RuleDefinition("REPEATED_003", "1.0.0", "Repeated same-user, same-merchant, same-amount activity", 2, "10m", "MEDIUM"),
    "DEVICE_CHANGE_002": RuleDefinition("DEVICE_CHANGE_002", "1.0.0", "Four or more devices for a user in 24 hours", 4, "24h", "MEDIUM"),
    "BEHAVIOR_SHIFT_004": RuleDefinition("BEHAVIOR_SHIFT_004", "1.0.0", "Amount materially above user historical baseline", 3, "30d", "MEDIUM"),
}


def detect_signals(frame: pd.DataFrame) -> pd.DataFrame:
    """Run the single canonical rule engine and return explainable signals.

    Only approved transactions are eligible for rules. Every temporal rule is
    evaluated against events available at the current event's timestamp.
    """
    data = frame.copy()
    data["timestamp"] = pd.to_datetime(data["timestamp"], utc=True)
    data["amount"] = pd.to_numeric(data["amount"], errors="coerce")
    data["signal_ids"] = [[] for _ in range(len(data))]
    data["evidence"] = [{} for _ in range(len(data))]
    approved = data["transaction_status"].eq("APPROVED") if "transaction_status" in data else pd.Series(True, index=data.index)

    def add(mask: pd.Series, rule: RuleDefinition, evidence: pd.Series) -> None:
        for idx in data.index[mask.fillna(False) & approved]:
            data.at[idx, "signal_ids"] = data.at[idx, "signal_ids"] + [rule.rule_id]
            item = data.at[idx, "evidence"].copy()
            item[rule.rule_id] = evidence.loc[idx]
            data.at[idx, "evidence"] = item

    # Rejected events must not influence temporal context or historical baselines.
    eligible = data.loc[approved]
    ordered = eligible.sort_values("timestamp")
    velocity = pd.Series(0.0, index=data.index)
    for _, group in ordered.groupby("user_id"):
        counts = group.set_index("timestamp")["event_id"].rolling("5min", closed="both").count()
        velocity.loc[group.index] = counts.to_numpy()
    add(velocity >= RULES["VELOCITY_005"].threshold, RULES["VELOCITY_005"], velocity.map(lambda x: {"events_in_window": int(x), "window": "5m"}))

    add(data["amount"] >= RULES["AMOUNT_SPIKE_001"].threshold, RULES["AMOUNT_SPIKE_001"], data["amount"].map(lambda x: {"amount": float(x), "threshold": 10000}))

    merchant = data.get("merchant_id", pd.Series("unknown", index=data.index)).astype(str)
    repeated_key = data["user_id"].astype(str) + "|" + merchant + "|" + data["amount"].round(2).astype(str)
    repeated = pd.Series(0.0, index=data.index)
    for _, group in ordered.assign(_key=repeated_key).groupby("_key"):
        timestamps = group["timestamp"]
        for idx, timestamp in timestamps.items():
            repeated.loc[idx] = int(((timestamps >= timestamp - timedelta(minutes=10)) & (timestamps <= timestamp)).sum())
    add(repeated >= RULES["REPEATED_003"].threshold, RULES["REPEATED_003"], repeated.map(lambda x: {"repeated_count": int(x), "window": "10m"}))

    devices = pd.Series(0.0, index=data.index)
    for _, group in ordered.groupby("user_id"):
        timestamps = group["timestamp"]
        for idx, timestamp in timestamps.items():
            window = group[(timestamps >= timestamp - timedelta(hours=24)) & (timestamps <= timestamp)]
            devices.loc[idx] = window["device_id"].nunique()
    add(devices >= RULES["DEVICE_CHANGE_002"].threshold, RULES["DEVICE_CHANGE_002"], devices.map(lambda x: {"distinct_devices": int(x), "window": "24h"}))

    baseline = pd.Series(float("nan"), index=data.index)
    for _, group in ordered.groupby("user_id"):
        timestamps = group["timestamp"]
        amounts = group["amount"]
        for idx, timestamp in timestamps.items():
            history = amounts[(timestamps < timestamp) & (timestamps >= timestamp - timedelta(days=30))]
            if not history.empty:
                baseline.loc[idx] = history.median()
    behavior = data["amount"] > (baseline * 10)
    add(behavior & baseline.gt(0), RULES["BEHAVIOR_SHIFT_004"], data["amount"].map(lambda x: {"amount": float(x), "baseline_rule": "prior_30d_median*10", "window": "30d"}))

    data["signal_count"] = data["signal_ids"].map(len)
    data["risk_score"] = data["signal_ids"].map(lambda ids: sum(_score(r) for r in ids))
    data["risk_band"] = pd.cut(data["risk_score"], bins=[-1, 0, 39, 69, 10_000], labels=["NONE", "LOW", "MEDIUM", "HIGH"])
    data["evidence_json"] = data["evidence"].map(json.dumps)
    data["human_review_required"] = data["signal_count"] > 0
    return data


def _score(rule_id: str) -> int:
    return {"VELOCITY_005": 25, "AMOUNT_SPIKE_001": 35, "REPEATED_003": 20, "DEVICE_CHANGE_002": 20, "BEHAVIOR_SHIFT_004": 20}[rule_id]
