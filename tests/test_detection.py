from datetime import UTC, datetime, timedelta
from decimal import Decimal

from cfgi_detection.rules import Event, score_events

BASE = datetime(2026, 12, 6, 12, 0, tzinfo=UTC)


def event(i: int, account: str = "acct_a", minutes: int = 0, amount: str = "100.00", device: str = "dev_1") -> Event:
    return Event(
        event_id=f"evt_{i}",
        account_token=account,
        event_time=BASE + timedelta(minutes=minutes),
        amount=Decimal(amount),
        device_token=device,
        country_code="CR",
    )


def rule_ids(signals):
    return {signal.rule_id for signal in signals}


def test_detects_velocity_pattern():
    events = [event(i, minutes=i) for i in range(5)]
    signals = score_events(events)
    assert "VELOCITY_005" in rule_ids(signals)
    velocity = next(s for s in signals if s.rule_id == "VELOCITY_005")
    assert velocity.evidence["events_in_window"] == 5
    assert velocity.score == 25


def test_detects_amount_spike():
    signals = score_events([event(1, amount="15000.00")])
    assert "AMOUNT_SPIKE_001" in rule_ids(signals)


def test_detects_multiple_devices():
    events = [event(i, device=f"dev_{i}", minutes=i * 10) for i in range(4)]
    signals = score_events(events)
    assert "DEVICE_CHANGE_002" in rule_ids(signals)


def test_normal_activity_does_not_create_false_positive_signals():
    events = [event(i, minutes=i * 60, amount="50.00", device="dev_1") for i in range(4)]
    assert score_events(events) == []


def test_window_boundary_does_not_trigger_velocity():
    events = [event(i, minutes=i * 6) for i in range(5)]
    assert "VELOCITY_005" not in rule_ids(score_events(events))


def test_rejected_events_are_not_analyzed():
    events = [
        Event(**{**event(i, minutes=i).__dict__, "status": "DECLINED"})
        for i in range(5)
    ]
    assert score_events(events) == []


def test_rejected_events_do_not_inflate_approved_velocity_window():
    rejected = [
        Event(**{**event(i, minutes=i).__dict__, "status": "DECLINED"})
        for i in range(10, 14)
    ]
    approved = [event(i, minutes=i) for i in range(5)]

    velocity = next(
        signal for signal in score_events(rejected + approved)
        if signal.rule_id == "VELOCITY_005"
    )

    assert velocity.evidence["events_in_window"] == 5


def test_synthetic_marker_is_present_in_fixtures():
    events = [event(1)]
    assert all(e.is_simulated for e in events)
