from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal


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


@dataclass(frozen=True)
class Signal:
    rule_id: str
    account_token: str
    score: int
    evidence: dict[str, object]


def _transactions(events: Iterable[Event]) -> list[Event]:
    return sorted(
        (e for e in events if e.event_type == "TRANSACTION" and e.status == "APPROVED"),
        key=lambda e: e.event_time,
    )


def detect_velocity(events: Iterable[Event], minimum_events: int = 5, window_minutes: int = 5) -> list[Signal]:
    """Flag accounts with minimum_events in a rolling time window."""
    tx = _transactions(events)
    signals: list[Signal] = []
    window = timedelta(minutes=window_minutes)
    for index, current in enumerate(tx):
        start = current.event_time - window
        matching = [e for e in tx[: index + 1] if e.account_token == current.account_token and e.event_time >= start]
        if len(matching) >= minimum_events:
            signals.append(Signal("VELOCITY_005", current.account_token, 25, {
                "events_in_window": len(matching),
                "window_minutes": window_minutes,
                "event_id": current.event_id,
            }))
    return _dedupe(signals)


def detect_amount_spike(events: Iterable[Event], minimum_amount: Decimal = Decimal(10000)) -> list[Signal]:
    """Flag a single unusually large synthetic transaction above a configured threshold."""
    return [
        Signal("AMOUNT_SPIKE_001", e.account_token, 35, {
            "amount": str(e.amount),
            "threshold": str(minimum_amount),
            "event_id": e.event_id,
        })
        for e in _transactions(events)
        if e.amount >= minimum_amount
    ]


def detect_multi_device(events: Iterable[Event], minimum_devices: int = 4, window_hours: int = 24) -> list[Signal]:
    """Flag an account using many devices in a bounded time window."""
    tx = _transactions(events)
    signals: list[Signal] = []
    window = timedelta(hours=window_hours)
    accounts = sorted({e.account_token for e in tx})
    for account in accounts:
        account_events = [e for e in tx if e.account_token == account]
        for current in account_events:
            matching = [e for e in account_events if current.event_time - window <= e.event_time <= current.event_time]
            devices = {e.device_token for e in matching}
            if len(devices) >= minimum_devices:
                signals.append(Signal("NEW_DEVICE_002", account, 20, {
                    "distinct_devices": len(devices),
                    "window_hours": window_hours,
                    "event_id": current.event_id,
                }))
                break
    return signals


def score_events(events: Iterable[Event]) -> list[Signal]:
    """Run the explainable rule set. Output is evidence, not a verdict."""
    materialized = list(events)
    return _dedupe(
        detect_velocity(materialized)
        + detect_amount_spike(materialized)
        + detect_multi_device(materialized)
    )


def _dedupe(signals: Iterable[Signal]) -> list[Signal]:
    seen: set[tuple[str, str]] = set()
    result: list[Signal] = []
    for signal in signals:
        key = (signal.rule_id, signal.account_token)
        if key not in seen:
            seen.add(key)
            result.append(signal)
    return result
