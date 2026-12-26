"""Recompute the paired transfer counts behind the camera-pan demo. Standard library only."""

import csv
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "results" / "camera-pan-seeds.csv"


def summarize(rows, condition):
    counts = Counter()
    for row in rows:
        pair = tuple(int(row[f"{condition}_{steps}"]) for steps in (50, 25))
        if not set(pair) <= {0, 1}:
            raise ValueError(f"Invalid outcome for seed {row['seed']}")
        counts[pair] += 1
    return counts[1, 1], counts[1, 0], counts[0, 1], counts[0, 0]


def main():
    with DATA.open(encoding="utf-8", newline="") as stream:
        runs = list(csv.DictReader(stream))
    if sorted(int(row["seed"]) for row in runs) != list(range(1000, 1050)):
        raise ValueError("Expected one row per starting state, seeds 1000 through 1049")
    for condition in ("nominal", "pan"):
        both, longer, shorter, neither = summarize(runs, condition)
        print(f"{condition}: 50 steps {both + longer}/50, 25 steps {both + shorter}/50")
        print(f"  Both {both}, 50 only {longer}, 25 only {shorter}, neither {neither}")
    clip = next(r for r in runs if r["seed"] == "1003")
    for chunk in (50, 25):
        field = f"pan_{chunk}"
        outcome = "success" if int(clip[field]) else "timeout"
        seconds = int(clip[f"{field}_steps"]) / 50  # Simulation control rate, Hz.
        print(f"Seed 1003, {chunk} steps: {outcome} after {seconds:.2f} s")


if __name__ == "__main__":
    main()
