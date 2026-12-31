"""Checks for the T14 spatial controls on a separate draw from the same study."""

import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path
import runpy

import pytest

from benchmarks.t14.recipe import score


CONTEXT = Path(__file__).resolve().parents[1] / "pipelines" / "layers" / "context"
study = runpy.run_path(str(CONTEXT / "analysis.py"))
DATA = study["DATA"]


@pytest.fixture(scope="module")
def result():
    return study["tables"](study["read"]())


def test_complete_paired_predictions():
    rows = study["read"]()
    assert len(rows) == 192
    assert Counter(r["boundary"] for r in rows) == {"0": 137, "1": 55}
    assert [study["layer"](r) for r in rows].count("L2/3") == 16
    assert list(rows[0]) == [
        "spot", "section", "x_pct", "y_pct", "reference", "boundary",
        *(a + i for a in "AIJBD" for i in "123"),
    ]
    assert sha256((DATA / "spots.csv").read_bytes()).hexdigest() == (
        "741062eb00abf6701dc9f6c97155b4daa1ba62787204ce7df2ee8a6097765746"
    )


def test_all_120_section_scores_use_t14_metric(result):
    rows = study["read"]()
    count = 0
    for r in result["scores"]:
        if r["reading"] == "mean" or r["group"] not in study["SECTIONS"]:
            continue
        subset = [row for row in rows if row["section"] == r["group"]]
        truth = [row["reference"] for row in subset]
        predictions = [row[r["arm"] + str(r["reading"])] for row in subset]
        check = score({"layers": sorted(set(truth)), "labels": truth}, {"labels": predictions})
        for key in ("macro_f1", "correct", "accuracy"):
            assert r[key] == pytest.approx(check[key], abs=1e-12)
        count += 1
    assert count == 120


def test_five_conditions_and_confusion_counts(result):
    scores = [r for r in result["scores"] if r["group"] == "All" and r["reading"] == "mean"]
    assert [r["arm"] for r in scores] == list("AIJBD")
    assert [r["correct"] for r in scores] == [434, 479, 412, 481, 488]
    assert [r["macro_f1"] for r in scores] == pytest.approx(
        [0.74795283, 0.82762558, 0.71386163, 0.83956031, 0.84885960], abs=1e-8
    )
    for r in scores:
        sub = [v for v in result["confusion"] if v["arm"] == r["arm"]]
        assert sum(v[v["reference"]] for v in sub) == r["correct"]
        assert sum(v[k] for v in sub for k in study["LAYERS"]) == 576


def test_all_paired_comparisons_and_sensitivity(result):
    expected = {
        "I-A": (0.0797, 66, 21), "I-J": (0.1138, 90, 23), "J-A": (-0.0341, 37, 59),
        "B-D": (-0.0093, 29, 36), "B-A": (0.0916, 72, 25), "D-A": (0.1009, 79, 25),
    }
    pairs = {(r["contrast"], r["group"], r["reading"]): r for r in result["contrasts"]}
    assert len(pairs) == 6 * 11 * 4
    for pair, (delta, gain, loss) in expected.items():
        r = pairs[pair, "All", "mean"]
        assert r["delta_f1"] == pytest.approx(delta, abs=.00005)
        assert (r["corrected"], r["introduced"]) == (gain, loss)
        assert r["both_correct"] + r["both_wrong"] + gain + loss == 576
        assert sum(r[f"change_{d}"] for d in range(-3, 4)) == 192
        permutations = [v for v in result["pairings"] if v["contrast"] == pair]
        assert len(permutations) == 6
        assert {v["net_correct"] for v in permutations} == {gain - loss}
    assert pairs["I-A", "R6", "mean"]["delta_f1"] == pytest.approx(-.0401, abs=.00005)
    assert pairs["B-D", "D1", "mean"]["delta_f1"] < 0 < pairs["B-D", "D2", "mean"]["delta_f1"]
    retained = [v["retained_delta"] for v in result["leave_one_out"] if v["contrast"] == "I-A"]
    assert len(retained) == 8
    assert [min(retained), max(retained)] == pytest.approx([.0645, .0968], abs=.00005)
    primary = pairs["I-A", "All", "mean"]
    assert [primary[f"change_{d}"] for d in range(-3, 4)] == [1, 4, 8, 142, 16, 15, 6]
    assert sum(r["net_correct"] for r in result["breakdown"]
               if r["contrast"] == "I-A" and r["group"] in ("L4", "L5")) == 29


@pytest.mark.parametrize("field,value", [
    ("spot", "T002"), ("reference", "L4"), ("I1", "invalid"), ("boundary", "2"),
    ("x_pct", "101"), ("section", "R9"), ("unexpected", "extra"),
])
def test_reject_incomplete_or_unexpected_fields(tmp_path, field, value):
    rows = study["read"]()
    rows[0][field] = value
    path = tmp_path / "bad.csv"
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    with pytest.raises(ValueError):
        study["read"](path)


def test_web_inputs_and_figure_files():
    text = (DATA / "m1-d.txt").read_text().splitlines()
    assert len(text) == 16
    assert all(len(line) == 16 and set(line) <= set(".0123456789") for line in text)
    for name in ("i", "j", "b"):
        assert (DATA / f"m1-{name}.png").read_bytes().startswith(b"\x89PNG")
    assert (DATA / "figures.pdf").read_bytes().startswith(b"%PDF-")
    assert (DATA / "overview.png").read_bytes().startswith(b"\x89PNG")
    assert (DATA / "footprints.png").read_bytes().startswith(b"\x89PNG")
    assert 'href="t14-context/"' in (DATA.parent / "index.html").read_text(encoding="utf-8")
