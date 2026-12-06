from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from .synthetic import REQUIRED_COLUMNS


@dataclass
class ValidationReport:
    valid: bool
    accepted_rows: int
    rejected_rows: int
    errors: list[str]


def ingest_csv(path: str | Path) -> tuple[pd.DataFrame, ValidationReport]:
    frame = pd.read_csv(path)
    return validate_and_normalize(frame)


def validate_and_normalize(frame: pd.DataFrame) -> tuple[pd.DataFrame, ValidationReport]:
    errors: list[str] = []
    missing_columns = [c for c in REQUIRED_COLUMNS if c not in frame.columns]
    if missing_columns:
        errors.append(f"missing_columns:{','.join(missing_columns)}")
        return pd.DataFrame(), ValidationReport(False, 0, len(frame), errors)

    normalized = frame.copy()
    normalized["timestamp"] = pd.to_datetime(normalized["timestamp"], utc=True, errors="coerce")
    normalized["amount"] = pd.to_numeric(normalized["amount"], errors="coerce")
    normalized["risk_label"] = pd.to_numeric(normalized["risk_label"], errors="coerce")

    invalid = (
        normalized[REQUIRED_COLUMNS].isna().any(axis=1)
        | (normalized["amount"] < 0)
        | (~normalized["risk_label"].isin([0, 1]))
        | normalized["event_id"].duplicated(keep=False)
        | normalized["transaction_id"].duplicated(keep=False)
    )
    rejected = int(invalid.sum())
    accepted = normalized.loc[~invalid].copy()
    accepted["risk_label"] = accepted["risk_label"].astype(int)
    accepted = accepted.drop_duplicates(subset=["event_id"], keep="first")
    report = ValidationReport(
        valid=rejected == 0,
        accepted_rows=len(accepted),
        rejected_rows=rejected,
        errors=errors + (["invalid_rows_present"] if rejected else []),
    )
    return accepted, report
