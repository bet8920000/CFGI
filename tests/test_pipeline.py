
import pandas as pd

from cfgi.detection import detect_signals
from cfgi.evaluation import evaluate
from cfgi.ingestion import validate_and_normalize
from cfgi.synthetic import generate_synthetic_events


def test_synthetic_generator_is_reproducible_and_large():
    first = generate_synthetic_events(10_000, seed=42)
    second = generate_synthetic_events(10_000, seed=42)
    assert len(first) == 10_000
    assert first.equals(second)
    assert {"event_id", "transaction_id", "timestamp", "amount", "user_id", "device_id", "transaction_status", "risk_label"}.issubset(first.columns)


def test_ingestion_rejects_missing_and_duplicate_values():
    frame = pd.DataFrame({"event_id": ["a", "a"], "transaction_id": ["t1", "t2"]})
    accepted, report = validate_and_normalize(frame)
    assert accepted.empty
    assert report.valid is False
    assert "missing_columns" in report.errors[0]


def test_ingestion_accepts_valid_synthetic_rows():
    frame = generate_synthetic_events(10_000).head(5)
    accepted, report = validate_and_normalize(frame)
    assert report.valid is True
    assert len(accepted) == 5


def test_metrics_are_calculated_from_pipeline_output():
    frame = detect_signals(generate_synthetic_events(10_000))
    result = evaluate(frame)
    assert 0 <= result["engine"]["precision"] <= 1
    assert 0 <= result["engine"]["recall"] <= 1
    assert result["engine"]["true_positive"] + result["engine"]["false_negative"] == int(frame.risk_label.sum())


def test_public_fixture_uses_anonymous_tokens_only():
    frame = generate_synthetic_events(10_000)
    values = " ".join(frame["user_id"].astype(str)) + " " + " ".join(frame["device_id"].astype(str))
    forbidden_markers = ("@", ".com", "cedula", "cédula", "pasaporte", "telefono", "teléfono", "iban")
    assert all(marker not in values.lower() for marker in forbidden_markers)
    assert frame["user_id"].str.startswith("usuario_anonimo_").all()
    assert frame["device_id"].str.startswith("dispositivo_anonimo_").all()
    assert frame["is_simulated"].eq(True).all()
