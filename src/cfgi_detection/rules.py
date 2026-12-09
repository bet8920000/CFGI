"""Compatibility facade for the canonical :mod:`cfgi.detection` engine.

The public Event/Signal API is retained for callers that use the typed event
model, but rule evaluation is delegated to the same engine used by the demo
pipeline and dashboard. This module intentionally contains no independent
rule implementation.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

import pandas as pd

from cfgi.detection import detect_signals


@dataclass(frozen=True)
class Event:
    event_id: str
    account_token: str
    event_time: datetime
    amount: Decimal
    device_token: str
    country_code: str
    event_type: str = "TRANSACTION"
    status: str = "APPROVED"
    is_simulated: bool = True
    merchant_token: str = "merchant_default"


@dataclass(frozen=True)
class Signal:
    rule_id: str
    account_token: str
    score: int
    evidence: dict[str, object]


def score_events(events: Iterable[Event]) -> list[Signal]:
    """Evaluate events with the canonical five-rule detection engine."""
    materialized = list(events)
    if not materialized:
        return []

    frame = pd.DataFrame(
        {
            "event_id": [event.event_id for event in materialized],
            "timestamp": [event.event_time for event in materialized],
            "amount": [float(event.amount) for event in materialized],
            "user_id": [event.account_token for event in materialized],
            "device_id": [event.device_token for event in materialized],
            "merchant_id": [event.merchant_token for event in materialized],
            "transaction_status": [event.status for event in materialized],
            "is_simulated": [event.is_simulated for event in materialized],
        }
    )
    result = detect_signals(frame)

    signals: list[Signal] = []
    seen: set[tuple[str, str]] = set()
    for row in result.itertuples(index=False):
        for rule_id in row.signal_ids:
            key = (rule_id, row.user_id)
            if key in seen:
                continue
            seen.add(key)
            evidence = dict(row.evidence.get(rule_id, {}))
            evidence.setdefault("event_id", row.event_id)
            signals.append(
                Signal(
                    rule_id=rule_id,
                    account_token=row.user_id,
                    score=_score(rule_id),
                    evidence=evidence,
                )
            )
    return signals


def _score(rule_id: str) -> int:
    return {
        "VELOCITY_005": 25,
        "AMOUNT_SPIKE_001": 35,
        "REPEATED_003": 20,
        "DEVICE_CHANGE_002": 20,
        "BEHAVIOR_SHIFT_004": 20,
    }[rule_id]
