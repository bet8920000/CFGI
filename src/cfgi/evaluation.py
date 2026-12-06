from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


def confusion(y_true: pd.Series, y_pred: pd.Series) -> dict[str, int]:
    return {
        "true_positive": int(((y_true == 1) & (y_pred == 1)).sum()),
        "false_positive": int(((y_true == 0) & (y_pred == 1)).sum()),
        "false_negative": int(((y_true == 1) & (y_pred == 0)).sum()),
        "true_negative": int(((y_true == 0) & (y_pred == 0)).sum()),
    }


def metrics(y_true: pd.Series, y_pred: pd.Series) -> dict[str, float | int]:
    c = confusion(y_true, y_pred)
    tp, fp, fn, tn = (c[k] for k in ("true_positive", "false_positive", "false_negative", "true_negative"))
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    fpr = fp / (fp + tn) if fp + tn else 0.0
    fnr = fn / (fn + tp) if fn + tp else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {**c, "precision": precision, "recall": recall, "f1_score": f1, "false_positive_rate": fpr, "false_negative_rate": fnr, "detection_rate": recall}


def evaluate(frame: pd.DataFrame) -> dict[str, object]:
    results: dict[str, object] = {"engine": metrics(frame["risk_label"], (frame["signal_count"] > 0).astype(int))}
    for rule_id in ["VELOCITY_005", "AMOUNT_SPIKE_001", "REPEATED_003", "DEVICE_CHANGE_002", "BEHAVIOR_SHIFT_004"]:
        predicted = frame["signal_ids"].map(lambda ids, current_rule=rule_id: int(current_rule in ids))
        results[rule_id] = metrics(frame["risk_label"], predicted)
    return results


def write_metrics(results: dict[str, object], path: str | Path) -> None:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
