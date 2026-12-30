"""Post hoc T14 controls on the archived spots. No fitting or model calls."""

import argparse
import csv
from collections import Counter
from fractions import Fraction
from pathlib import Path
from statistics import mean

if __package__:
    from . import analysis as base
else:
    import analysis as base

# Module order breaks ties in benchmarks/t14/recipe.py. D2 has no L1 or separate L2.
MODULES = ("L4", "WM", "L1", "L5", "L2", "L6", "L3")
SOURCES = {"table": 100, "grid": 9}
COLUMNS = ["spot", *(f"{src}_M{i}" for src in SOURCES for i in range(1, 8))]
STRATA = ("both", "table_only", "grid_only", "neither")


def read_markers(path=base.DATA / "markers.csv"):
    """Read the two integer vectors by spot ID, independent of file order."""
    vectors = {}
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != COLUMNS:
            raise ValueError("Unexpected marker columns")
        for r in reader:
            key = r["spot"]
            if key in vectors or None in r:
                raise ValueError(f"Duplicate code or extra field at {key}")
            vectors[key] = {}
            for src, end in SOURCES.items():
                values = [r[f"{src}_M{i}"] for i in range(1, 8)]
                if any(not v or not v.isascii() or not v.isdigit() or int(v) > end for v in values):
                    raise ValueError(f"Invalid {src} scores at {key}")
                vectors[key][src] = tuple(map(int, values))
    return vectors


def eligible(section, include_l2=False):
    """Yield (module index, output code) in the order printed on the page."""
    for i, name in enumerate(MODULES):
        if section in base.DONORS["D2"]:
            if include_l2 and name == "L2":
                name = "L3"
            elif name in ("L1", "L2"):
                continue
        yield i, name


def peaks(vector, section):
    """Return all highest-scoring allowed labels, with the fixed call first."""
    candidates = list(eligible(section))
    highest = max(vector[i] for i, _ in candidates)
    return tuple(name for i, name in candidates if vector[i] == highest)


def can_lead(table, grid, section, reference, include_l2=False):
    """Can any module for the reference tie or lead at some table weight in [0,1]?

    Intersect its pairwise win intervals exactly. Scores at weights zero and one
    are grid/9 and table/100. Multiply by 900 before comparing. If two modules
    map to one label, either may win. No reference is used for the fixed calls.
    """
    candidates = list(eligible(section, include_l2))
    for i, label in candidates:
        if label != reference:
            continue
        low, high = 0, 1
        for j, _ in candidates:
            left = 100 * (grid[i] - grid[j])
            right = 9 * (table[i] - table[j])
            if left < 0 and right < 0:
                break
            if left < 0:
                low = max(low, Fraction(-left, right - left))
            if right < 0:
                high = min(high, Fraction(left, left - right))
        else:
            if low <= high:
                return True
    return False


def classify(rows, vectors):
    """Attach label-free rule calls and separate reference-dependent diagnostics."""
    if len(vectors) != len(rows) or set(vectors) != {r["spot"] for r in rows}:
        raise ValueError("Expected one marker record for every spot")
    out = []
    for r in rows:
        v = vectors[r["spot"]]
        table, grid = (peaks(v[k], r["section"]) for k in SOURCES)
        ref = r["reference"]
        group = STRATA[2 * (ref not in table) + (ref not in grid)]
        out.append(dict(r, table=table[0], grid=grid[0], table_top=table, grid_top=grid,
                        stratum=group, blend=can_lead(**v, section=r["section"], reference=ref),
                        blend_l23=can_lead(**v, section=r["section"], reference=ref, include_l2=True)))
    return out


def subsets(rows):
    yield "all", rows
    for name in STRATA:
        yield name, [r for r in rows if r["stratum"] == name]
    # The following are separate sensitivity views and overlap the four strata.
    yield "either", [r for r in rows if r["stratum"] != "neither"]
    yield "table_miss", [r for r in rows if r["reference"] not in r["table_top"]]
    for name in ("blend", "blend_l23"):
        yield name + "_miss", [r for r in rows if not r[name]]


def repeat_counts(rows, arm):
    """Each spot counts once in the 0/1/2/3 histogram, including unanimous errors."""
    keys = [arm + str(i) for i in base.PASSES]
    hist = Counter(sum(r[k] == r["reference"] for k in keys) for r in rows)
    same_error = sum(r[keys[0]] != r["reference"] and len({r[k] for k in keys}) == 1 for r in rows)
    return dict(arm=arm, correct=sum(i * n for i, n in hist.items()),
                **{f"pass_{i}": sum(r[k] == r["reference"] for r in rows)
                   for i, k in enumerate(keys, 1)},
                **{f"hits_{i}": hist[i] for i in range(4)}, same_error=same_error)


def tables(rows):
    rules, limits, readings, changes, spots = [], [], [], [], []
    for r in rows:
        spots.append(dict(spot=r["spot"], section=r["section"], stratum=r["stratum"],
                          table_top="|".join(r["table_top"]), grid_top="|".join(r["grid_top"]),
                          blend=int(r["blend"]), blend_l23=int(r["blend_l23"])))
    sections = {s: [r for r in rows if r["section"] == s] for s in base.SECTIONS}
    groups = {"All": base.SECTIONS, **base.DONORS, **{s: (s,) for s in sections}}
    for group, names in groups.items():
        subset = [r for s in names for r in sections[s]]
        for src in SOURCES:
            correct = sum(r[src] == r["reference"] for r in subset)
            rules.append(dict(group=group, source=src, spots=len(subset), correct=correct,
                              accuracy=correct / len(subset),
                              macro_f1=mean(base.section_f1(sections[s], src) for s in names),
                              ties=sum(len(r[src + "_top"]) > 1 for r in subset),
                              covered=sum(r["reference"] in r[src + "_top"] for r in subset)))
        limits.append(dict(group=group, spots=len(subset),
                           either=sum(r["stratum"] != "neither" for r in subset),
                           blend=sum(r["blend"] for r in subset),
                           blend_l23=sum(r["blend_l23"] for r in subset)))
        for stratum, part in subsets(subset):
            meta = dict(group=group, stratum=stratum, spots=len(part), judgments=3 * len(part))
            for arm in base.ARMS:
                readings.append(dict(**meta, **repeat_counts(part, arm)))
            for pair in base.PAIRS:
                p = base.paired(part, pair)
                changes.append(dict(**meta, contrast=pair, before_correct=p["before_correct"],
                                    before_wrong=meta["judgments"] - p["before_correct"],
                                    after_correct=p["after_correct"], corrected=p["corrected"],
                                    introduced=p["introduced"], net_correct=p["net_correct"],
                                    improved=sum(p[f"change_{n}"] for n in (1, 2, 3)),
                                    unchanged=p["change_0"],
                                    worse=sum(p[f"change_{n}"] for n in (-1, -2, -3))))
    return dict(marker_rules=rules, marker_limits=limits, marker_readings=readings,
                marker_changes=changes, marker_spots=spots)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Write five marker-check CSV tables")
    args = parser.parse_args()
    results = tables(classify(base.read(), read_markers()))
    for rule in results["marker_rules"]:
        if rule["group"] == "All":
            print(f"{rule['source']} maximum   {rule['correct']}/{rule['spots']} correct   "
                  f"macro F1 {rule['macro_f1']:.4f}   {rule['covered']} covered including ties")
    limit = results["marker_limits"][0]
    print(f"Hindsight coverage   either {limit['either']}   any blend {limit['blend']}   "
          f"any blend with D2 L2/3 remapping {limit['blend_l23']}")
    for item in results["marker_changes"]:
        if item["group"] == "All" and item["contrast"] == "I-A" and item["stratum"] in STRATA:
            print(f"{item['stratum']:12} {item['spots']:3} spots   "
                  f"A {item['before_correct']:3}   I {item['after_correct']:3}   "
                  f"net {item['net_correct']:+3} / {item['judgments']}")
    if args.out:
        base.export(results, args.out)
