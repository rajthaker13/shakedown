"""Recompute the paired transfer counts behind the camera-pan demo. Standard library only."""

import csv
import json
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


def check_angles(runs):
    """Check all pan angles against the viewer data, preserving seed pairings."""
    path = DATA.parents[1] / "apps/web/src/lib/demo-matrix.json"
    matrix = json.loads(path.read_text(encoding="utf-8"))
    columns = {column["label"]: column["id"] for column in matrix["columns"]}
    expected = {row["seed"] for row in runs}
    totals = Counter()
    for angle in (0, 1, 2, 4):
        key = f"camera-pan@{angle}" if angle else "nominal"
        cells = matrix["cells"][key]
        outcomes = {
            steps: cells[columns[f"act-chunk{steps}"]]["outcomes"]
            for steps in (50, 25)
        }
        for steps, by_seed in outcomes.items():
            if set(by_seed) != expected or any(type(v) is not bool for v in by_seed.values()):
                raise ValueError(f"Invalid outcomes for {key}, {steps} steps")
            if angle in (0, 1):
                prefix = "pan" if angle else "nominal"
                for row in runs:
                    if by_seed[row["seed"]] != int(row[f"{prefix}_{steps}"]):
                        raise ValueError(f"CSV disagrees with {key}, seed {row['seed']}")
            if angle:
                totals[steps] += sum(by_seed.values())
        pairs = Counter((outcomes[50][s], outcomes[25][s]) for s in expected)
        counts = [pairs[p] for p in ((1, 1), (1, 0), (0, 1), (0, 0))]
        print(f"{key}: both, 50 only, 25 only, neither = {counts}")
    n = 3 * len(expected)
    print(f"Three pans, same {len(expected)} seeds: 50 steps {totals[50]}/{n}, "
          f"25 steps {totals[25]}/{n}")


def main():
    with DATA.open(encoding="utf-8", newline="") as stream:
        runs = list(csv.DictReader(stream))
    if sorted(int(row["seed"]) for row in runs) != list(range(1000, 1050)):
        raise ValueError("Expected one row per starting state, seeds 1000 through 1049")
    for condition in ("nominal", "pan"):
        both, longer, shorter, neither = summarize(runs, condition)
        print(f"{condition}: 50 steps {both + longer}/50, 25 steps {both + shorter}/50")
        print(f"  Both {both}, 50 only {longer}, 25 only {shorter}, neither {neither}")
    check_angles(runs)
    clip = next(r for r in runs if r["seed"] == "1003")
    for chunk in (50, 25):
        field = f"pan_{chunk}"
        outcome = "success" if int(clip[field]) else "timeout"
        seconds = int(clip[f"{field}_steps"]) / 50  # Simulation control rate, Hz.
        print(f"Seed 1003, {chunk} steps: {outcome} after {seconds:.2f} s")


if __name__ == "__main__":
    main()
