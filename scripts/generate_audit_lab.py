from pathlib import Path

from cfgi.audit_lab import write_artifacts

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    paths = write_artifacts(root, seed=2027)
    print(f"audit_lab_seed=2027 artifacts={len(paths)}")
    for name, path in sorted(paths.items()):
        print(f"{name}={path}")
