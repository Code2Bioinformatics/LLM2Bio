"""Check T14 against local logistic regression and measure the map ablation."""

from collections import Counter
import csv
from importlib.resources import files
import json
from math import isclose
from pathlib import Path
from statistics import mean

from sklearn.metrics import f1_score
from llm2bio import catalog, verify


HERE = Path(__file__).resolve().parent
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
    if len(spots) != 192 or names != [f"S{i}" for i in range(1, 9)]:
        raise ValueError("Expected 192 spots across eight sections")
    summary = [section_scores([s for s in spots if s["section"] == name]) for name in names]
    verify("t14")
    task = next(item for item in catalog() if item["id"] == "t14")
    evidence = files("llm2bio").joinpath("data", "evidence", task["evidence_file"])
    ref = json.loads(evidence.read_bytes())
    for field, method in [("model", "map_table"), ("comparison", "logistic")]:
        if any(not isclose(row[method], x, abs_tol=1e-12, rel_tol=0)
               for row, x in zip(summary, ref[field], strict=True)):
            raise ValueError(f"T14 {method} section scores differ from the catalog")
    delta = [row["map_table"] - row["table"] for row in summary]
    leave_one_out = [mean(delta[:i] + delta[i+1:]) for i in range(len(delta))]
    print("Section   " + "   ".join(f"{name:>10}" for name in METHODS))
    for name, row in zip(names, summary, strict=True):
        print(f"{name:<10}" + "   ".join(f"{row[k]:10.8f}" for k in METHODS))
    print("Mean      " + "   ".join(f"{mean(row[k] for row in summary):10.8f}" for k in METHODS))
    print("Main comparison | map_table vs logistic")
    print("Map ablation | table to map_table")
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
