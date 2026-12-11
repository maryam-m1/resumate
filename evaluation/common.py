import csv
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATASET = HERE / "dataset"
RESULTS = HERE / "results"
sys.path.insert(0, str(HERE.parent / "backend"))

os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def numbers(row, names):
    return [float(row[name]) for name in names if (row.get(name) or "").strip()]
