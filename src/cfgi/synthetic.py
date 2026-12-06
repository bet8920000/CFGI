from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = [
    "event_id", "transaction_id", "timestamp", "amount", "user_id",
    "device_id", "transaction_status", "risk_label",
]


def generate_synthetic_events(n_records: int = 10_000, seed: int = 42) -> pd.DataFrame:
    if n_records < 10_000:
        raise ValueError("n_records must be at least 10000")
    rng = np.random.default_rng(seed)
    start = pd.Timestamp("2026-01-01T00:00:00Z")
    timestamps = start + pd.to_timedelta(rng.integers(0, 30 * 24 * 60, n_records), unit="m")
    users = rng.integers(1, 2_001, n_records)
    amounts = np.round(rng.lognormal(mean=3.7, sigma=0.7, size=n_records), 2)
    df = pd.DataFrame({
        "event_id": [f"evt_{i:06d}" for i in range(n_records)],
        "transaction_id": [f"txn_{i:06d}" for i in range(n_records)],
        "timestamp": timestamps,
        "amount": amounts,
        "user_id": [f"usuario_anonimo_{u:05d}" for u in users],
        "device_id": [f"dispositivo_anonimo_{u:05d}_01" for u in users],
        "transaction_status": "APPROVED",
        "risk_label": 0,
        "merchant_id": [f"comercio_sintetico_{int(i):04d}" for i in rng.integers(1, 500, n_records)],
        "scenario": "LEGITIMATE_NORMAL",
        "is_simulated": True,
    })

    # Inject labeled, fully fictitious scenarios. A fixed seed makes the demo reproducible.
    cursor = 0
    for scenario, groups in [("VELOCITY", 30), ("AMOUNT_SPIKE", 30), ("REPEATED", 20), ("DEVICE_CHANGE", 20), ("BEHAVIOR_SHIFT", 20)]:
        for group in range(groups):
            size = 6 if scenario == "VELOCITY" else (11 if scenario == "BEHAVIOR_SHIFT" else 3)
            idx = np.arange(cursor, cursor + size) % n_records
            cursor += size
            user = f"usuario_anonimo_{scenario.lower()}_{group:03d}"
            base_time = start + pd.to_timedelta(int(group + 1), unit="D")
            df.loc[idx, "user_id"] = user
            df.loc[idx, "timestamp"] = [base_time + pd.to_timedelta(int(j * (1 if scenario == "VELOCITY" else 30)), unit="m") for j in range(size)]
            df.loc[idx, "risk_label"] = 1
            df.loc[idx, "scenario"] = scenario
            df.loc[idx, "amount"] = np.round(15000 + rng.random(size) * 3000, 2) if scenario == "AMOUNT_SPIKE" else df.loc[idx, "amount"]
            if scenario == "REPEATED":
                df.loc[idx, "amount"] = 125.0
                df.loc[idx, "merchant_id"] = "comercio_sintetico_repetido"
            if scenario == "DEVICE_CHANGE":
                df.loc[idx, "device_id"] = [f"dispositivo_anonimo_{user}_{j:02d}" for j in range(size)]
            if scenario == "BEHAVIOR_SHIFT":
                baseline_idx, anomaly_idx = idx[:8], idx[8:]
                df.loc[baseline_idx, "risk_label"] = 0
                df.loc[baseline_idx, "scenario"] = "LEGITIMATE_NORMAL"
                df.loc[baseline_idx, "amount"] = np.round(40 + rng.random(len(baseline_idx)) * 30, 2)
                df.loc[anomaly_idx, "amount"] = np.round(2000 + rng.random(len(anomaly_idx)) * 300, 2)

    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    return df.sort_values("timestamp").reset_index(drop=True)


def write_synthetic_dataset(path: str | Path, n_records: int = 10_000, seed: int = 42) -> pd.DataFrame:
    frame = generate_synthetic_events(n_records=n_records, seed=seed)
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(destination, index=False)
    return frame
