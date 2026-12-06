from pathlib import Path

from cfgi.detection import detect_signals
from cfgi.evaluation import evaluate, write_metrics
from cfgi.ingestion import ingest_csv
from cfgi.synthetic import write_synthetic_dataset

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "synthetic" / "cfgi_events.csv"
REPORT = ROOT / "reports" / "metrics.json"


def main() -> None:
    write_synthetic_dataset(DATA, n_records=10_000, seed=42)
    ingested, validation = ingest_csv(DATA)
    if not validation.valid:
        raise RuntimeError(f"Synthetic dataset failed validation: {validation.errors}")
    detected = detect_signals(ingested)
    results = evaluate(detected)
    write_metrics(results, REPORT)
    print(f"rows={len(detected)} signals={int((detected.signal_count > 0).sum())}")
    print(f"validation={validation}")
    print(f"metrics={REPORT}")


if __name__ == "__main__":
    main()
