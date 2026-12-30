"""Regression tests for the handbook and the archived paper edition."""

from collections import Counter
import csv
import json
import math
from pathlib import Path
import runpy
from statistics import mean

import pytest

from llm2bio import catalog, verify
from llm2bio.cli import main
from llm2bio.results import _aggregate


ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "docs"
EVIDENCE = ROOT / "src/llm2bio/data/evidence"


def records(name):
    with (SITE / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def test_handbook_recomputes_both_scores_and_preserves_the_paper():
    paper = catalog()
    book = catalog(edition="handbook")
    scores = verify(edition="handbook")
    assert [r["id"] for r in book] == [f"t{i:02}" for i in range(1, 34)]
    assert len(paper) == 23
    changes = {"t08", "t10", "t14"}
    for old, new in zip(paper, book[:23], strict=True):
        key = old["id"]
        assert new["id"] == key
        assert new["model"] == pytest.approx(old["model"], abs=1e-10)
        assert (old["comparison"] != new["comparison"]) == (key in changes)
        assert (new["evidence_file"] == key + ".json") == (key not in changes)
    assert sum(r["evidence_file"].startswith("handbook-") for r in book) == 13
    outcomes = Counter()
    ties = []
    for row, score in zip(book, scores, strict=True):
        assert score["id"] == row["id"]
        assert row["handbook_page"] == int(row["id"][1:]) + 4
        sign = {"higher": 1, "lower": -1}[row["direction"]]
        delta = (row["model"] - row["comparison"]) * sign
        outcomes[(delta > 0) - (delta < 0)] += 1
        if delta == 0:
            ties.append(row["id"])
    assert outcomes == {1: 14, -1: 15, 0: 4}
    assert ties == ["t06", "t15", "t25", "t33"]


def test_handbook_downloads_and_web_scores():
    rows = catalog(edition="handbook")
    source = (SITE / "assets/results.js").read_text(encoding="utf-8")
    payload = source.split("window.L2B_HANDBOOK = ", 1)[1]
    assert json.JSONDecoder().raw_decode(payload)[0] == rows
    for row, record in zip(rows, records("results-33.csv"), strict=True):
        assert {k: str(v) for k, v in row.items()} == record
    comparisons = records("comparisons.csv")
    assert [r["id"] for r in comparisons] == [f"E{i:03}" for i in range(1, 213)]
    keys = {r["id"].upper() for r in rows}
    for r in comparisons:
        assert r["task"] in keys
        assert 39 <= int(r["handbook_page"]) <= 54
        assert r["preferred"] in {"Higher", "Lower"}
        assert r["source"].startswith("https://")
        assert all(math.isfinite(float(r[name])) for name in ("llm_score", "comparator_score"))


def test_cell_division_pooled_accuracy_field_average_and_calibration():
    data = json.loads((EVIDENCE / "handbook-t31.json").read_text(encoding="utf-8"))
    fields = data["field"]
    assert Counter(fields) == {1: 23, 2: 20, 3: 12, 4: 5}
    for key, count, balanced, brier in [
        ("model", 35, 0.5679347826086957, 0.2508533333333333),
        ("comparison", 36, 0.543840579710145, 0.2319137184921833),
    ]:
        pairs = list(zip(data[key + "_probability"], data["outcome"], strict=True))
        assert all(0 <= p <= 1 and y in (0, 1) for p, y in pairs)
        hits = [int((p > 0.5) == y) for p, y in pairs]
        assert hits == data[key] and sum(hits) == count
        by_field = [mean(h for f, h in zip(fields, hits, strict=True) if f == field)
                    for field in sorted(set(fields))]
        assert mean(by_field) == pytest.approx(balanced, abs=1e-12)
        assert mean((p - y) ** 2 for p, y in pairs) == pytest.approx(brier, abs=1e-12)


def test_sse_reduction_uses_totals_and_rejects_invalid_errors():
    assert _aggregate("sse_reduction", [0, 1], [1, 3]) == 0.75
    assert _aggregate("sse_reduction", [3], [2]) == -0.5
    for values, reference in [([1], [0]), ([-1], [1]), ([1], [-1]),
                              ([1], [1, 2]), ([1], [math.inf]), ([math.nan], [1])]:
        with pytest.raises(ValueError):
            _aggregate("sse_reduction", values, reference)


def test_cli_edition_selection(capsys):
    assert main(["verify", "t31", "--edition", "handbook"]) == 0
    assert "T31  OK  model 0.58333333  comparison 0.60000000" in capsys.readouterr().out
    assert main(["results", "T10"]) == 0
    assert json.loads(capsys.readouterr().out) == [catalog()[9]]
    with pytest.raises(ValueError):
        verify("t31")
    with pytest.raises(ValueError):
        catalog(edition="unknown")


def test_velocity_evidence():
    checker = runpy.run_path(str(ROOT / "pipelines/velocity/verify.py"))
    assert checker["verify"]() == (87, 10945, 720)
