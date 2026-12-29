"""Recompute T14 paired spot transitions and equal-section macro F1."""

from collections import Counter
import csv
import json
from pathlib import Path
from statistics import mean

from sklearn.metrics import f1_score


HERE = Path(__file__).resolve().parent
SCORES = HERE.parents[1] / "src" / "llm2bio" / "data" / "evidence" / "t14.json"
METHODS = ["table", "map_table", "outline", "marker", "logistic"]


def section_scores(rows):
    """Classes were sampled four times per section, including white matter."""
    true = [r["reference"] for r in rows]
    labels = sorted(set(true))
    if len(labels) not in {5, 7} or set(Counter(true).values()) != {4}:
        raise ValueError("The labeled test set differs from the balanced design")
    results = {}
    for method in METHODS:
        guess = [r[method] for r in rows]
        if not set(guess).issubset(labels):
            raise ValueError(f"Unknown layer in {method}")
        results[method] = float(f1_score(true, guess, labels=labels, average="macro", zero_division=0))
    return results


def transitions(rows):
    return Counter((r["table"] == r["reference"], r["map_table"] == r["reference"])
                   for r in rows)


def replay():
    with (HERE / "labels.csv").open(encoding="ascii", newline="") as f:
        spots = list(csv.DictReader(f))
    names = sorted({s["section"] for s in spots})
    if len(spots) != 192 or len(names) != 8:
        raise ValueError("Expected 192 spots across eight sections")
    summary = [section_scores([s for s in spots if s["section"] == name]) for name in names]
    ref = json.loads(SCORES.read_text(encoding="utf-8"))
    for field, method in [("model", "map_table"), ("comparison", "table")]:
        if any(abs(row[method] - x) > 1e-12
               for row, x in zip(summary, ref[field], strict=True)):
            raise ValueError("Section scores differ from the release catalog")
    delta = [row["map_table"] - row["table"] for row in summary]
    leave_one_out = [mean(delta[:i] + delta[i+1:]) for i in range(len(delta))]
    print("Section   " + "   ".join(f"{name:>10}" for name in METHODS))
    for name, row in zip(names, summary, strict=True):
        print(f"{name:<10}" + "   ".join(f"{row[k]:10.8f}" for k in METHODS))
    print("Mean      " + "   ".join(f"{mean(row[k] for row in summary):10.8f}" for k in METHODS))
    for desc, subset in [
        ("All", spots), ("Boundary", [s for s in spots if s["boundary"] == "1"]),
        ("Interior", [s for s in spots if s["boundary"] == "0"]),
    ]:
        counts = transitions(subset)
        print(f"{desc:9s}  n={len(subset):3d}  correct both {counts[True, True]:3d}  "
              f"fixed {counts[False, True]:2d}  lost {counts[True, False]:2d}  "
              f"wrong both {counts[False, False]:2d}")
    print(f"Mean paired change {mean(delta):+.8f}")
    print(f"After dropping one section {min(leave_one_out):+.8f} to {max(leave_one_out):+.8f}")
    return summary, transitions(spots)


if __name__ == "__main__":
    replay()
