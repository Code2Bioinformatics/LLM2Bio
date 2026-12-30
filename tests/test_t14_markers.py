"""Independent checks for the post hoc T14 controls on the existing resample."""

import csv
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, permutations

import pytest

from benchmarks.t14 import recipe
from pipelines.layers.context import analysis, markers


@pytest.fixture(scope="module")
def records():
    return markers.classify(analysis.read(), markers.read_markers())


@pytest.fixture(scope="module")
def result(records):
    return markers.tables(records)


def test_same_spots_and_recipe(records, result):
    assert list(markers.MODULES) == recipe.ALIASES
    assert sha256((analysis.DATA / "markers.csv").read_bytes()).hexdigest() == (
        "494766ae324b4ada47b81d272ecb43d3520760c9dc30bc25c92cc810f574f154"
    )
    vectors = markers.read_markers()
    assert markers.classify(analysis.read(), dict(reversed(vectors.items()))) == records
    for s in result["marker_rules"]:
        if s["group"] not in analysis.SECTIONS:
            continue
        part = [r for r in records if r["section"] == s["group"]]
        truth = [r["reference"] for r in part]
        allowed = sorted(set(truth))
        keep = [i for i, label in enumerate(recipe.ALIASES) if label in allowed]
        predictions = [recipe.ALIASES[max(keep, key=vectors[r["spot"]][s["source"]].__getitem__)]
                       for r in part]
        assert predictions == [r[s["source"]] for r in part]
        gold = recipe.score({"layers": allowed, "labels": truth}, {"labels": predictions})
        assert s["correct"] == gold["correct"]
        assert s["macro_f1"] == pytest.approx(gold["macro_f1"], abs=1e-12)
    table, grid = [s for s in result["marker_rules"] if s["group"] == "All"]
    assert (table["correct"], table["ties"], table["covered"]) == (103, 3, 104)
    assert (grid["correct"], grid["ties"], grid["covered"]) == (111, 31, 129)
    assert [table["macro_f1"], grid["macro_f1"]] == pytest.approx([0.50791924345, 0.54056443556])


def test_rule_decisions_do_not_use_the_reference(records):
    # All ties count for coverage, but the fixed rule takes the first allowed module.
    assert markers.peaks([1, 2, 9, 3, 8, 3, 3], "R1") == ("L1",)
    assert markers.peaks([1, 2, 9, 3, 8, 3, 3], "R5") == ("L5", "L6", "L3")
    rows = [dict(r, reference="WM") for r in analysis.read()]
    changed = markers.classify(rows, markers.read_markers())
    for r, other in zip(records, changed, strict=True):
        for key in ("table", "grid", "table_top", "grid_top"):
            assert r[key] == other[key]


def test_mixture_including_isolated_ties():
    # M1 can tie M2 and M3 only at w = 5/14.
    grid = (4, 5, 3, 0, 0, 0, 0)
    assert markers.can_lead((50, 30, 70, 0, 0, 0, 0), grid, "R1", "L4")
    assert not markers.can_lead((49, 30, 70, 0, 0, 0, 0), grid, "R1", "L4")
    assert markers.can_lead((49, 30, 70, 0, 0, 0, 0), grid, "R5", "L4")


def test_exact_bounds_against_all_pairwise_crossings(records, result):
    # Independent construction. A top line has to lead at an endpoint or a crossing.
    vectors = markers.read_markers()
    for r in records:
        v = vectors[r["spot"]]
        for extra in (False, True):
            names = recipe.ALIASES.copy()
            if r["section"] in analysis.DONORS["D2"]:
                names[2] = None
                names[4] = "L3" if extra else None
            lines = [(name, Fraction(t, 100), Fraction(g, 9))
                     for name, t, g in zip(names, v["table"], v["grid"], strict=True) if name]
            weights = {0, 1}
            for (_, t, g), (_, u, h) in combinations(lines, 2):
                slope = (t - g) - (u - h)
                if slope and 0 <= (h - g) / slope <= 1:
                    weights.add((h - g) / slope)
            reachable = set()
            for w in weights:
                scores = [(w * t + (1 - w) * g, name) for name, t, g in lines]
                reachable.update(name for value, name in scores if value == max(scores)[0])
            assert (r["reference"] in reachable) == r["blend_l23" if extra else "blend"]
    assert result["marker_limits"][0] == dict(group="All", spots=192, either=138, blend=139, blend_l23=142)
    assert [r["spot"] for r in records if r["stratum"] == "neither" and r["blend"]] == ["T114"]


def test_grid_responses_beyond_the_relaxed_bound(records):
    remaining = [r for r in records if not r["blend_l23"]]
    covered = {r["spot"] for r in records if r["stratum"] == "neither" and r["blend_l23"]}
    assert covered == {"T114", "T115", "T132", "T145"}
    assert len(remaining) == 50 and all(r["stratum"] == "neither" for r in remaining)
    calls = Counter((r[f"B{i}"] == r["reference"], r[f"D{i}"] == r["reference"])
                    for r in remaining for i in analysis.PASSES)
    assert calls == {(True, True): 84, (True, False): 16, (False, True): 16, (False, False): 34}


def test_correction_opportunities_across_pass_pairings(records):
    neither = [r for r in records if r["stratum"] == "neither"]
    other = [r for r in records if r["stratum"] != "neither"]
    for part, wrong, correct, net, gains, losses in (
        (neither, 75, 87, 24, (33, 34), (9, 10)),
        (other, 67, 347, 21, (32, 36), (11, 15)),
    ):
        results = [analysis.paired(part, "I-A", before=p) for p in permutations(analysis.PASSES)]
        assert len(results) == 6 and 3 * len(part) == wrong + correct
        assert all(r["before_correct"] == correct and r["net_correct"] == net for r in results)
        for field, bounds in (("corrected", gains), ("introduced", losses)):
            values = [r[field] for r in results]
            assert (min(values), max(values)) == bounds


def test_partitions_recover_the_frozen_calls(records, result):
    assert Counter(r["stratum"] for r in records) == {
        "both": 95, "table_only": 9, "grid_only": 34, "neither": 54
    }
    counts = {(r["group"], r["stratum"], r["contrast"]): r for r in result["marker_changes"]}
    for (group, stratum, pair), r in counts.items():
        assert r["before_correct"] + r["before_wrong"] == r["judgments"] == 3 * r["spots"]
        assert r["corrected"] - r["introduced"] == r["net_correct"] == r["after_correct"] - r["before_correct"]
        assert r["improved"] + r["unchanged"] + r["worse"] == r["spots"]
        if stratum == "all":
            for key in ("spots", "corrected", "introduced", "net_correct", "improved", "unchanged", "worse"):
                assert sum(counts[group, k, pair][key] for k in markers.STRATA) == r[key]
    n = counts["All", "neither", "I-A"]
    assert (n["before_correct"], n["after_correct"], n["corrected"], n["introduced"]) == (87, 111, 34, 10)
    assert (n["improved"], n["unchanged"], n["worse"]) == (18, 31, 5)
    assert [counts[g, "neither", "I-A"]["net_correct"] for g in ("D1", "D2", "R6")] == [21, 3, -2]
    assert [counts["All", k, "I-A"]["net_correct"] for k in ("both", "table_only", "grid_only")] == [7, 0, 14]
    assert counts["All", "neither", "B-D"]["corrected"] == counts["All", "neither", "B-D"]["introduced"] == 16


def test_repeated_hits_and_consistent_errors(result):
    for r in result["marker_readings"]:
        assert sum(r[f"hits_{i}"] for i in range(4)) == r["spots"]
        assert sum(i * r[f"hits_{i}"] for i in range(4)) == r["correct"]
        assert sum(r[f"pass_{i}"] for i in range(1, 4)) == r["correct"]
        assert r["same_error"] <= r["hits_0"]
    part = [r for r in result["marker_readings"] if r["group"] == "All" and r["stratum"] == "neither"]
    assert [r["correct"] for r in part] == [87, 111, 89, 112, 112]
    assert [r["hits_3"] for r in part] == [23, 33, 23, 32, 30]
    assert [r["same_error"] for r in part] == [18, 13, 13, 11, 9]


@pytest.mark.parametrize("column,value", [
    ("spot", "T002"), ("spot", "T999"), ("table_M2", "101"), ("grid_M2", "10"),
    ("table_M4", "-1"), ("grid_M5", ""), ("grid_M6", "1.5"), ("reference", "L4"),
])
def test_bad_marker_files(tmp_path, column, value):
    with (analysis.DATA / "markers.csv").open(newline="") as src:
        rows = list(csv.DictReader(src))
    rows[0][column] = value
    path = tmp_path / "bad.csv"
    with path.open("w", newline="") as dest:
        writer = csv.DictWriter(dest, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    with pytest.raises(ValueError):
        markers.classify(analysis.read(), markers.read_markers(path))
