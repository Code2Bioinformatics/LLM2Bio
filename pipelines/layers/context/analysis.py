"""Recompute the T14 follow-up from the public paired predictions. No model calls."""

import argparse
import csv
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path
from statistics import mean

DATA = Path(__file__).resolve().parents[3] / "docs" / "t14-context"
ARMS = "AIJBD"
PAIRS = ("I-A", "I-J", "J-A", "B-D", "B-A", "D-A")
PASSES = (1, 2, 3)
SECTIONS = tuple(f"R{i}" for i in range(1, 9))
DONORS = {"D1": SECTIONS[:4], "D2": SECTIONS[4:]}
CLASSES = ("L1", "L2", "L3", "L4", "L5", "L6", "WM")
LAYERS = CLASSES[:3] + ("L2/3",) + CLASSES[3:]
FIELDS = ["spot", "section", "x_pct", "y_pct", "reference", "boundary"]
PREDICTIONS = [a + str(i) for a in ARMS for i in PASSES]


def layer(row, key="reference"):
    """D2 uses L3 as the code for the joint L2/3 annotation."""
    if row[key] == "L3" and row["section"] in DONORS["D2"]:
        return "L2/3"
    return row[key]


def read(path=DATA / "spots.csv"):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != FIELDS + PREDICTIONS:
            raise ValueError("Unexpected columns")
        rows = list(reader)
    if len(rows) != 192 or {r["spot"] for r in rows} != {f"T{i:03}" for i in range(1, 193)}:
        raise ValueError("Expected 192 distinct spot codes")
    for section in SECTIONS:
        part = [r for r in rows if r["section"] == section]
        allowed = CLASSES if section in DONORS["D1"] else CLASSES[2:]
        if Counter(r["reference"] for r in part) != {label: 4 for label in allowed}:
            raise ValueError(f"{section} needs four spots per reference class")
        for r in part:
            if None in r or any(r[k] not in allowed for k in PREDICTIONS):
                raise ValueError(f"Invalid prediction or row length at {r['spot']}")
            if r["boundary"] not in ("0", "1") or any(
                not r[k].isdigit() or int(r[k]) > 100 for k in ("x_pct", "y_pct")
            ):
                raise ValueError(f"Invalid spot metadata at {r['spot']}")
    return rows


def section_f1(rows, key):
    """Call only on one complete section and one pass."""
    reference = Counter(r["reference"] for r in rows)
    predicted = Counter(r[key] for r in rows)
    hits = Counter(r[key] for r in rows if r[key] == r["reference"])
    return mean(2 * hits[c] / (reference[c] + predicted[c]) for c in reference)


def paired(rows, pair, passes=PASSES, before=None):
    """Correctness transitions. Each target contributes once to the histogram."""
    a, _, b = pair
    order = passes if before is None else before
    matched = [(a + str(i), b + str(j)) for i, j in zip(passes, order, strict=True)]
    gained = lost = both = switched = 0
    histogram = Counter()
    for r in rows:
        net = 0
        for after_key, before_key in matched:
            new, old = r[after_key], r[before_key]
            hit, prior = new == r["reference"], old == r["reference"]
            gained += hit and not prior
            lost += prior and not hit
            both += hit and prior
            switched += not hit and not prior and new != old
            net += hit - prior
        histogram[net] += 1
    n = len(rows) * len(passes)
    return dict(corrected=gained, introduced=lost, net_correct=gained - lost,
                before_correct=both + lost, after_correct=both + gained,
                both_correct=both, both_wrong=n - both - gained - lost,
                changed_wrong_to_wrong=switched,
                **{f"change_{d}": histogram[d] for d in range(-3, 4)})


def strata(rows):
    for label in LAYERS:
        yield label, [r for r in rows if layer(r) == label]
    for i, name in enumerate(("Interior", "Boundary")):
        yield name, [r for r in rows if r["boundary"] == str(i)]


def tables(rows):
    by_section = {s: [r for r in rows if r["section"] == s] for s in SECTIONS}
    f1 = {(s, a, i): section_f1(part, a + str(i))
          for s, part in by_section.items() for a in ARMS for i in PASSES}
    groups = {"All": SECTIONS, **DONORS, **{s: (s,) for s in SECTIONS}}
    scores, contrasts, omissions = [], [], []
    for group, sections in groups.items():
        subset = [r for r in rows if r["section"] in sections]
        for passes in (PASSES, (1,), (2,), (3,)):
            n = len(subset) * len(passes)
            meta = dict(group=group, reading="mean" if len(passes) == 3 else passes[0],
                        targets=len(subset), judgments=n)
            value = {}
            for a in ARMS:
                value[a] = mean(f1[s, a, i] for s in sections for i in passes)
                keys = [a + str(i) for i in passes]
                correct = sum(r[k] == r["reference"] for r in subset for k in keys)
                agreement = [r[x] == r[y] for r in subset for x, y in combinations(keys, 2)]
                scores.append(dict(**meta, arm=a, macro_f1=value[a], correct=correct,
                                   accuracy=correct / n, agreement=mean(agreement) if agreement else ""))
            for pair in PAIRS:
                a, _, b = pair
                contrasts.append(dict(**meta, contrast=pair, delta_f1=value[a] - value[b],
                                      **paired(subset, pair, passes)))
    for pair in PAIRS:
        a, _, b = pair
        for omit in SECTIONS:
            keep = [f1[s, a, i] - f1[s, b, i] for s in SECTIONS if s != omit for i in PASSES]
            omissions.append(dict(contrast=pair, omitted=omit, retained_delta=mean(keep)))
    breakdown = [dict(group=name, targets=len(sub), judgments=len(sub)*3, contrast=pair,
                      **paired(sub, pair)) for name, sub in strata(rows) for pair in PAIRS]
    matchings = [dict(contrast=pair, before_order="-".join(map(str, order)),
                      **paired(rows, pair, before=order))
                 for pair in PAIRS for order in permutations(PASSES)]
    matrices = []
    for a in ARMS:
        counts = Counter((layer(r), layer(r, a + str(i))) for r in rows for i in PASSES)
        for ref in LAYERS:
            matrices.append(dict(arm=a, reference=ref, **{y: counts[ref, y] for y in LAYERS}))
    return dict(scores=scores, contrasts=contrasts, leave_one_out=omissions,
                breakdown=breakdown, pairings=matchings, confusion=matrices)


def export(results, folder):
    folder.mkdir(exist_ok=True, parents=True)
    for name, records in results.items():
        with (folder / f"{name}.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=records[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Also write six CSV tables to this directory")
    args = parser.parse_args()
    result = tables(read())
    for item in result["scores"]:
        if item["group"] == "All" and item["reading"] == "mean":
            print(f"{item['arm']}    F1 {item['macro_f1']:.4f}    {item['correct']}/576 correct")
    for item in result["contrasts"]:
        if item["group"] == "All" and item["reading"] == "mean":
            print(f"{item['contrast']}  ΔF1 {item['delta_f1']:+.4f}   "
                  f"{item['corrected']} corrected, {item['introduced']} introduced")
    if args.out:
        export(result, args.out)
