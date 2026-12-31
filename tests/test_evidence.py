"""Test score reconstruction from the catalog and its linked evidence alone."""

from collections import Counter
import json
import math
from pathlib import Path
import runpy
from shutil import copyfile
from statistics import mean

import pytest

from llm2bio import catalog, selected, verify
from llm2bio.cli import main
from llm2bio.results import _aggregate


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "src/llm2bio/data/evidence"


def test_standalone_score_package(monkeypatch, tmp_path):
    rows = catalog()
    files = {r[key] for r in rows for key in ("evidence_file", "comparison_file") if key in r}
    assert len(files) == 54
    (tmp_path / "evidence").mkdir()
    copyfile(EVIDENCE.parent / "selected.json", tmp_path / "selected.json")
    for name in files:
        copyfile(EVIDENCE / name, tmp_path / "evidence" / name)
    monkeypatch.setattr(selected, "DATA", tmp_path)
    scores = verify()
    assert len(scores) == len(rows) == 38
    for score, row in zip(scores, rows, strict=True):
        assert score["id"] == row["id"]
        for side in ("model", "comparison"):
            assert score[side] == pytest.approx(row[side], abs=1e-10)


@pytest.mark.parametrize("file_key", ("evidence", "comparison"))
def test_reject_modified_bytes_on_either_side(file_key):
    row = catalog()[0]
    row[file_key + "_sha256"] = "0" * 64
    with pytest.raises(ValueError, match=file_key + " checksum mismatch"):
        selected.verify_selected(row)


@pytest.mark.parametrize("field,bad", [
    ("evidence_id", "t09"), ("group_width", 2), ("units", 2),
    ("aggregation", "rmse"), ("comparison_file", "t09.json"),
    ("comparison_unit", "cell"), ("comparison_units", 1),
    ("comparison_aggregation", "rmse"), ("model", 0.9), ("comparison", 0.9),
])
def test_reject_mislabeled_measurements(field, bad):
    row = catalog()[0]
    row[field] = bad
    with pytest.raises(ValueError):
        selected.verify_selected(row)


def test_catalog_requires_unique_ids_and_consistent_evidence(monkeypatch, tmp_path):
    rows = catalog()
    monkeypatch.setattr(selected, "DATA", tmp_path)
    for malformed in ([], [rows[0], rows[0]], [dict(rows[-1], evidence_id="t01")]):
        (tmp_path / "selected.json").write_text(json.dumps(malformed), encoding="utf-8")
        with pytest.raises(ValueError):
            catalog()


def test_cell_division_pooled_accuracy_field_average_and_calibration():
    row = catalog()[30]
    data = json.loads((EVIDENCE / row["comparison_file"]).read_text(encoding="utf-8"))
    microscopy = json.loads((EVIDENCE / row["evidence_file"]).read_text(encoding="utf-8"))
    assert sum(microscopy["groups"][0]["model"]) == row["model"] * 60 == 51
    assert sum(data["comparison"]) == row["comparison"] * 60 == 36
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


def test_velocity_direction_uses_cell_wise_cosines():
    row = catalog()[9]
    vectors = json.loads((EVIDENCE / row["evidence_file"]).read_text(encoding="utf-8"))
    control = json.loads((EVIDENCE / row["comparison_file"]).read_text(encoding="utf-8"))
    cosine = []
    for cell in vectors["groups"]:
        a, b = cell["model"], cell["target"]
        assert len(a) == len(b) == 8
        scale = math.hypot(*a) * math.hypot(*b)
        cosine.append(sum(x * y for x, y in zip(a, b, strict=True)) / scale if scale else 0)
    assert len(cosine) == len(control["comparison"]) == 145
    assert mean(cosine) == pytest.approx(row["model"], abs=1e-12)
    assert mean(control["comparison"]) == pytest.approx(row["comparison"], abs=1e-12)


def test_sse_reduction_uses_totals_and_rejects_invalid_errors():
    assert _aggregate("sse_reduction", [0, 1], [1, 3]) == 0.75
    assert _aggregate("sse_reduction", [3], [2]) == -0.5
    for values, reference in [([1], [0]), ([-1], [1]), ([1], [-1]),
                              ([1], [1, 2]), ([1], [math.inf]), ([math.nan], [1])]:
        with pytest.raises(ValueError):
            _aggregate("sse_reduction", values, reference)


def test_cli_paired_scores(capsys):
    assert main(["verify", "t31"]) == 0
    assert "T31  OK  model 0.85000000  comparison 0.60000000" in capsys.readouterr().out
    assert main(["results", "T10"]) == 0
    assert json.loads(capsys.readouterr().out) == [catalog()[9]]
    with pytest.raises(ValueError):
        verify("t99")
    with pytest.raises(ValueError):
        catalog(edition="unknown")


def test_velocity_evidence():
    checker = runpy.run_path(str(ROOT / "pipelines/velocity/verify.py"))
    assert checker["verify"]() == (37, 5730, 720)
    preds, refs, strata = checker["load_vectors"]()
    slots = checker["verify_catalog"](preds, refs)
    # The first atlas page contains the 25 rows in the released reader example.
    main = checker["MAIN"]
    lines = (ROOT / "docs/inputs/t10/response.txt").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 25
    for pos, line in enumerate(lines, 1):
        query, *grades = line.split(",")
        assert query == f"Q{pos:02}"
        assert preds[main, "S atlas"][slots[main, 1, pos]] == tuple(map(int, grades))
    # Check the matching by cell, which cannot be inferred by zipping two files.
    rows = checker["calculate"](preds, refs, strata)
    assert (rows[0]["left_higher"], rows[0]["right_higher"]) == (108, 37)
    split = next(r for r in rows if r["study"] == checker["SPLIT"] and r["question"] == "Atlas")
    assert split["difference"] == pytest.approx(0.09630479386, abs=1e-10)
    assert split["left_reassigned"] == pytest.approx(0.63230315766, abs=1e-10)
