"""Score recorded T01 section orders with tied reference stages."""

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


SOURCE = Path(__file__).with_name("trials.csv")
CHECKSUM = "c286a7bfe08d2c97506114d270571c84037ecad915014a535e8e1433a7e59e8f"
FIELDS = (
    "trial", "kind", "cohort", "experiment", "condition", "display",
    "phase", "display_stages", "answer",
)
COUNTS = {
    "reader": {"chick": 30, "mouse": 49, "stroke_follow_up": 42,
               "artista": 9, "artista_follow_up": 15},
    "rule": {"chick": 5, "mouse": 7, "stroke_follow_up": 24, "artista": 3},
}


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
        raise ValueError("The archived trial table has changed")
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


def replay() -> dict:
    rows = trials()
    result = {}
    for kind in COUNTS:
        subset = [r for r in rows if r["kind"] == kind]
        groups = defaultdict(list)
        for row in subset:
            groups[row["experiment"], row["condition"]].append(row)
        summaries = [
            {"experiment": experiment, "condition": condition, **summarize(group)}
            for (experiment, condition), group in groups.items()
        ]
        result[kind] = {"trials": subset, "summaries": summaries}
    return result


def report(results: dict) -> None:
    for kind, label in (("reader", "Reader responses"), ("rule", "Diagnostic rule outputs")):
        data = results[kind]
        print(f"\n{label} ({len(data['trials'])})")
        print(f"{'Experiment':<20}{'Condition':<25}{'Exact':>7}{'Pairs':>9}"
              f"{'Pair acc':>10}{'Tau-b':>9}{'Rho':>9}")
        for row in data["summaries"]:
            exact = f"{row['exact']}/{row['trials']}"
            pairs = f"{row['correct_pairs']}/{row['total_pairs']}"
            print(f"{row['experiment']:<20}{row['condition']:<25}{exact:>7}{pairs:>9}"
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
