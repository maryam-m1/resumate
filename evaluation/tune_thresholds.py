import argparse
import json

from common import DATASET, RESULTS, read_csv, write_csv

import numpy as np

from app.services.embeddings import encode
from app.services.scoring import THRESHOLDS_PATH, status_for

STATUSES = ("Matched", "Partially Matched", "Missing")


def macro_f1(expected, found):
    values = []
    for status in STATUSES:
        hit = sum(e == status and f == status for e, f in zip(expected, found))
        total = sum(e == status for e in expected) + sum(f == status for f in found)
        values.append(2 * hit / total if total else 0.0)
    return sum(values) / len(values)


def best_thresholds(similarities, expected):
    steps = [round(value, 2) for value in np.arange(0.20, 0.96, 0.01)]
    options = []
    for lower in steps:
        for upper in steps:
            if upper - lower < 0.1:
                continue
            score = macro_f1(expected, [status_for(value, upper, lower) for value in similarities])
            options.append((score, upper, lower))
    top = max(option[0] for option in options)
    ties = [option for option in options if option[0] == top]
    return ties[len(ties) // 2]


def main():
    parser = argparse.ArgumentParser(description="Tune the matching thresholds on dataset/skillPairs.csv")
    parser.add_argument("--save", action="store_true", help="write the new thresholds so the app uses them")
    options = parser.parse_args()

    rows = read_csv(DATASET / "skillPairs.csv")
    first = encode([row["jobSkill"] for row in rows])
    second = encode([row["resumeSkill"] for row in rows])
    similarities = [float(np.dot(a, b)) for a, b in zip(first, second)]
    expected = [row["label"] for row in rows]
    current = json.loads(THRESHOLDS_PATH.read_text(encoding="utf-8"))
    before = macro_f1(expected, [status_for(value, current["upper"], current["lower"]) for value in similarities])
    score, upper, lower = best_thresholds(similarities, expected)

    print(f"Current  upper {current['upper']}  lower {current['lower']}  macro F1 {before:.3f}")
    print(f"Best     upper {upper}  lower {lower}  macro F1 {score:.3f}")
    write_csv(RESULTS / "skillPairSimilarities.csv", [
        {**row, "similarity": round(value, 3), "predicted": status_for(value, upper, lower)}
        for row, value in zip(rows, similarities)
    ])
    if options.save:
        THRESHOLDS_PATH.write_text(json.dumps({"upper": float(upper), "lower": float(lower), "tuned": True}), encoding="utf-8")
        print("Saved. Restart the backend to use them.")
    else:
        print("Nothing saved. Run again with --save to use the best values.")


if __name__ == "__main__":
    main()
