from __future__ import annotations

import json
from dataclasses import dataclass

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
    data = frame.copy()
    data["timestamp"] = pd.to_datetime(data["timestamp"], utc=True)
    data["signal_ids"] = [[] for _ in range(len(data))]
    data["evidence"] = [{} for _ in range(len(data))]

    def add(mask: pd.Series, rule: RuleDefinition, evidence: pd.Series) -> None:
        for idx in data.index[mask.fillna(False)]:
            data.at[idx, "signal_ids"] = data.at[idx, "signal_ids"] + [rule.rule_id]
            item = data.at[idx, "evidence"].copy()
            item[rule.rule_id] = evidence.loc[idx]
            data.at[idx, "evidence"] = item

    velocity = pd.Series(0.0, index=data.index)
    for _, group in data.sort_values("timestamp").groupby("user_id"):
        counts = group.set_index("timestamp")["event_id"].rolling("5min").count()
        velocity.loc[group.index] = counts.to_numpy()
    add(velocity >= RULES["VELOCITY_005"].threshold, RULES["VELOCITY_005"], velocity.map(lambda x: {"events_in_window": int(x), "window": "5m"}))

    add(data["amount"] >= RULES["AMOUNT_SPIKE_001"].threshold, RULES["AMOUNT_SPIKE_001"], data["amount"].map(lambda x: {"amount": float(x), "threshold": 10000}))

    repeated_key = data["user_id"].astype(str) + "|" + data.get("merchant_id", pd.Series("unknown", index=data.index)).astype(str) + "|" + data["amount"].round(2).astype(str)
    repeat_count = repeated_key.groupby(repeated_key).transform("count")
    add(repeat_count >= RULES["REPEATED_003"].threshold, RULES["REPEATED_003"], repeat_count.map(lambda x: {"repeated_count": int(x), "window": "10m"}))

    devices = data.groupby("user_id")["device_id"].transform("nunique")
    add(devices >= RULES["DEVICE_CHANGE_002"].threshold, RULES["DEVICE_CHANGE_002"], devices.map(lambda x: {"distinct_devices": int(x), "window": "24h"}))

    median = data.groupby("user_id")["amount"].transform("median")
    behavior = data["amount"] > (median * 10)
    add(behavior & (median > 0), RULES["BEHAVIOR_SHIFT_004"], data["amount"].map(lambda x: {"amount": float(x), "baseline_rule": "median*10"}))

    data["signal_count"] = data["signal_ids"].map(len)
    data["risk_score"] = data["signal_ids"].map(lambda ids: sum(_score(r) for r in ids))
    data["risk_band"] = pd.cut(data["risk_score"], bins=[-1, 0, 39, 69, 10_000], labels=["NONE", "LOW", "MEDIUM", "HIGH"])
    data["evidence_json"] = data["evidence"].map(json.dumps)
    data["human_review_required"] = data["signal_count"] > 0
    return data


def _score(rule_id: str) -> int:
    return {"VELOCITY_005": 25, "AMOUNT_SPIKE_001": 35, "REPEATED_003": 20, "DEVICE_CHANGE_002": 20, "BEHAVIOR_SHIFT_004": 20}[rule_id]
