"""Recompute the ARTISTA density-map comparison and section-order controls."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import combinations
import json
from math import comb, sqrt
from pathlib import Path
from statistics import correlation, fmean
from string import ascii_uppercase
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from llm2bio import catalog, verify


SOURCE = Path(__file__).with_name("trials.csv")
CHECKSUM = "d4a69284200f92ef439177ffd23443da657c35cd45a3e71ad33bb003d62bb56c"
FIELDS = (
    "trial", "kind", "cohort", "experiment", "condition", "display",
    "role", "display_stages", "answer",
)
COUNTS = {
    "reader": {"chick": 30, "mouse": 49, "stroke_planes": 42,
               "artista": 15, "artista_geometry": 15},
    "rule": {"chick": 5, "mouse": 7, "stroke_planes": 24, "artista": 3},
}
CONDITIONS = ("density_maps", "expression_modules", "density_modules",
              "density_modules_equal_counts")


def score(stages: list[int], answer: str) -> dict:
    """Resolve anonymous letters, ignoring pairs with tied reference stages."""
    n = len(stages)
    if not 2 <= n <= 26 or sorted(answer) != list(ascii_uppercase[:n]):
        raise ValueError("Expected each display letter exactly once")
    if any(type(stage) is not int for stage in stages) or len(set(stages)) < 2:
        raise ValueError("Expected at least two distinct integer stages")
    ordered = [stages[ascii_uppercase.index(letter)] for letter in answer]
    correct = sum(early < late for early, late in combinations(ordered, 2))
    wrong = sum(early > late for early, late in combinations(ordered, 2))
    total = correct + wrong

    # A predicted order is strict. Only the reference can contain ties.
    tau = (correct - wrong) / sqrt(total * comb(n, 2))
    groups = Counter(ordered)
    midranks = {}
    before = 0
    for stage, count in sorted(groups.items()):
        midranks[stage] = before + (count + 1) / 2
        before += count
    rho = correlation(range(n), [midranks[s] for s in ordered])
    return {
        "exact": int(wrong == 0),
        "correct_pairs": correct,
        "total_pairs": total,
        "pair_accuracy": correct / total,
        "tau_b": tau,
        "rho": rho,
    }


def trials() -> list[dict]:
    """Load only the released anonymous records and verify the expected coverage."""
    text = SOURCE.read_text(encoding="ascii")
    if sha256(text.encode("ascii")).hexdigest() != CHECKSUM:
        raise ValueError("The trial table checksum does not match")
    table = csv.DictReader(text.splitlines())
    if tuple(table.fieldnames or ()) != FIELDS:
        raise ValueError("Unexpected trial columns")
    rows = []
    seen = set()
    for row in table:
        key = row["trial"]
        if key in seen or row["kind"] not in COUNTS:
            raise ValueError(f"Unexpected trial {key}")
        seen.add(key)
        stages = [int(x) for x in row["display_stages"].split()]
        if sorted(set(stages)) != list(range(1, 1 + len(set(stages)))):
            raise ValueError(f"Expected consecutive stage ranks in {key}")
        rows.append({**row, **score(stages, row["answer"])})
    for kind, expected in COUNTS.items():
        actual = Counter(r["experiment"] for r in rows if r["kind"] == kind)
        if actual != expected:
            raise ValueError(f"Unexpected experiment counts for {kind}")
    return rows


def summarize(rows: list[dict]) -> dict:
    """Pool cross-stage pair counts and average rank correlations per presentation."""
    right = sum(r["correct_pairs"] for r in rows)
    total = sum(r["total_pairs"] for r in rows)
    return {
        "exact": sum(r["exact"] for r in rows),
        "trials": len(rows),
        "correct_pairs": right,
        "total_pairs": total,
        "pair_accuracy": right / total,
        "mean_tau_b": fmean(r["tau_b"] for r in rows),
        "mean_rho": fmean(r["rho"] for r in rows),
    }


def main_comparison(rows: list[dict]) -> dict:
    """Apply the single count ordering to the three shuffled density displays."""
    task = next(r for r in catalog() if r["id"] == "t01")
    verified, = verify("t01")
    displays = [r for r in rows if r["role"] == "summary"]
    count, = [r for r in rows if r["condition"] == "total_count"]
    if (task["condition"] != "density_maps" or len(displays) != 3
            or any(r["condition"] != task["condition"] for r in displays)):
        raise ValueError("Expected three ARTISTA density maps")
    stages = count["display_stages"].split()
    count_order = [stages[ascii_uppercase.index(letter)] for letter in count["answer"]]
    matches = []
    for row in displays:
        shown = row["display_stages"].split()
        answer = "".join(ascii_uppercase[shown.index(stage)] for stage in count_order)
        matches.append(score(list(map(int, shown)), answer)["exact"])
    model = fmean(r["exact"] for r in displays)
    comparison = fmean(matches)
    if (model, comparison) != (verified["model"], verified["comparison"]):
        raise ValueError("T01 trial scores disagree with the task evidence")
    return dict(task="T01", condition=task["condition"], metric=task["metric"],
                n=len(displays), model=model, comparison_name=task["comparison_name"],
                comparison=comparison, delta=model - comparison)


def replay() -> dict:
    rows = trials()
    result = {"summary": main_comparison(rows)}
    for kind in COUNTS:
        subset = [r for r in rows if r["kind"] == kind]
        groups = defaultdict(list)
        for row in subset:
            groups[row["experiment"], row["condition"]].append(row)
        summaries = [
            {"experiment": experiment, "condition": condition, "role": group[0]["role"],
             **summarize(group)}
            for (experiment, condition), group in groups.items()
        ]
        result[kind] = {"trials": subset, "summaries": summaries}
    result["representations"] = [
        dict(task="T01", condition=r["condition"], role=r["role"], readings=r["trials"],
             score=r["exact"] / r["trials"])
        for r in result["reader"]["summaries"] if r["condition"] in CONDITIONS
    ]
    return result


def report(results: dict) -> None:
    summary = results["summary"]
    print(f"T01  ARTISTA | {summary['metric']} across three shuffles of five sections")
    print(f"{summary['condition']} {summary['model']:.4f}  "
          f"{summary['comparison_name']} {summary['comparison']:.4f}")
    print("The same count ordering applies to every shuffle.")
    for kind, label in (("reader", "Reader responses"), ("rule", "Diagnostic rule outputs")):
        data = results[kind]
        print(f"\n{label} ({len(data['trials'])})")
        print(f"{'Experiment':<18}{'Role':<13}{'Condition':<30}{'Exact':>7}{'Pairs':>9}"
              f"{'Pair acc':>10}{'Tau-b':>9}{'Rho':>9}")
        for row in data["summaries"]:
            exact = f"{row['exact']}/{row['trials']}"
            pairs = f"{row['correct_pairs']}/{row['total_pairs']}"
            print(f"{row['experiment']:<18}{row['role']:<13}{row['condition']:<30}"
                  f"{exact:>7}{pairs:>9}"
                  f"{row['pair_accuracy']:>10.4f}{row['mean_tau_b']:>9.4f}"
                  f"{row['mean_rho']:>9.4f}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Include individual trial scores")
    args = parser.parse_args()
    results = replay()
    if args.json:
        print(json.dumps(results, indent=2, allow_nan=False))
    else:
        report(results)


if __name__ == "__main__":
    main()
