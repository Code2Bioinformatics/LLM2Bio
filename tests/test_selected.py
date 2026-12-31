"""Regression tests for the research catalog and its shareable examples."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from zipfile import ZipFile

import pytest

from llm2bio import catalog, verify
from llm2bio.cli import main
from llm2bio.selected import reduce_group

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ROWS = catalog()
CODES = [f"t{i:02}" for i in range(1, 39)]


def test_one_record_per_study():
    assert [r["id"] for r in ROWS] == CODES
    assert Counter(r["mode"] for r in ROWS) == {"Image": 12, "Image + table": 17, "Table": 9}
    assert sum(len(r["packet"]["images"]) for r in ROWS) == 95
    assert sum(r["selection_count"] for r in ROWS) == 143
    assert sum(r["selection_count"] > 1 for r in ROWS) == 25
    assert [r["id"] for r in ROWS if "comparison_file" in r] == [
        f"t{i:02}" for i in (1, 2, 7, 9, 10, 11, 12, 13, 21, 22, 24, 28, 29, 30, 31, 32)
    ]
    assert [r["evidence_id"] for r in ROWS] == CODES[:-1] + ["t39"]


def test_all_paired_results():
    checks = verify()
    assert [r["id"] for r in checks] == CODES
    outcomes = Counter()
    for r, checked in zip(ROWS, checks, strict=True):
        assert r["units"] == checked["units"]
        for key in ["model", "comparison"]:
            assert abs(checked[key] - r[key]) <= 1e-10
        gap = (r["model"] - r["comparison"]) * (1 if r["direction"] == "higher" else -1)
        outcomes["tie" if abs(gap) < 1e-10 else "model" if gap > 0 else "control"] += 1
    assert outcomes == {"model": 26, "tie": 6, "control": 6}
    assert catalog(edition="selected") == ROWS
    assert [r["comparison_name"] for r in ROWS[-5:]] == [
        "U/S residual", "Scrublet", "Seurat", "Linear trend", "Tangram"
    ]
    assert [round(r["model"], 6) for r in ROWS[-5:]] == [
        0.334813, 0.893229, 0.781250, 94.791679, 0.648137
    ]
    assert verify("T39", edition="selected") == verify("T38") == [checks[-1]]
    with pytest.raises(ValueError):
        verify("t99")


@pytest.mark.parametrize("r", ROWS, ids=CODES)
def test_portable_example(r):
    code = r["id"]
    folder, packet = DOCS / "inputs" / code, r["packet"]
    assert all(r[k].strip() for k in [
        "question", "prepare", "display", "answer", "decode", "model_input", "limit",
        "condition", "packet_unit", "reference_method", "reference_status", "reference_gap"
    ])
    assert r["source"].startswith("https://") and r["paper"].startswith("https://")
    assert packet["english_tokens"] > 0 and packet["historical_text_tokens"] > 0
    assert bool(packet["images"]) == (r["mode"] != "Table")
    assert bool(packet.get("table")) == (r["mode"] == "Table")
    assert packet["preview"] in (range(1, len(packet["images"])+1) if packet["images"] else (0,))
    for kind in ("prompt", "response"):
        content = (folder / f"{kind}.txt").read_bytes()
        assert sha256(content).hexdigest() == packet[kind + "_sha256"]
        assert not re.search(r"[\u3400-\u9fff]|[A-Z]:[\\/]|/Users/|[\\/]\.[a-z]+[\\/]|/root/", content.decode())
    prompt = (folder / "prompt.txt").read_text(encoding="utf-8")
    response = (folder / "response.txt").read_text(encoding="utf-8")
    assert "response.txt" not in prompt
    assert prompt.strip() and response.strip() and response.strip() not in prompt
    assert len(list(folder.glob("*.png"))) == len(packet["images"])
    for j, image in enumerate(packet["images"], 1):
        name = f"{j:02}.png"
        assert name in prompt
        data = (folder / name).read_bytes()
        assert sha256(data).hexdigest() == image["sha256"]
        assert image["width"] == int.from_bytes(data[16:20], "big")
        assert image["height"] == int.from_bytes(data[20:24], "big")
    page = (folder / "README.md").read_text(encoding="utf-8")
    assert f"#input-{code}" in page and r["question"] in page
    assert response.rstrip() in page.split("<details>")[1].split("</details>")[0]
    for name in re.findall(r"\]\(([^)]+)\)", page):
        if not name.startswith("https://"):
            assert (folder / name).resolve().exists(), name


def test_csv_and_browser_views():
    with (DOCS / "results-38.csv").open(newline="", encoding="utf-8") as fh:
        data = list(csv.DictReader(fh))
    for row, exported in zip(ROWS, data, strict=True):
        assert exported["task"] == row["id"].upper()
        assert all(exported[k] == str(row[k]) for k in ("metric", "model", "comparison", "direction"))
        assert int(exported["recorded_conditions"]) == row["selection_count"]
    subprocess.run([sys.executable, str(ROOT / "scripts/sync_inputs.py"), "--check"], check=True)


def test_cli_inputs(capsys):
    assert main(["inputs"]) == 0
    assert len(capsys.readouterr().out.splitlines()) == 38
    assert main(["inputs", "T12"]) == 0
    assert json.loads(capsys.readouterr().out) == ROWS[11]
    assert main(["verify", "t02", "--edition", "selected"]) == 0
    assert "model 0.78413886" in capsys.readouterr().out
    for key in ("t38", "T39"):
        assert main(["inputs", key]) == 0
        assert json.loads(capsys.readouterr().out) == ROWS[-1]


@pytest.mark.parametrize("key", ("t02", "t37", "t36", "t38", "t39"))
def test_zip_only_contains_the_input(tmp_path, key):
    subprocess.run([sys.executable, str(ROOT / "scripts/pack_input.py"), key, "--out", str(tmp_path)],
                   check=True)
    if key == "t39":
        key = "t38"
    folder = DOCS / "inputs" / key
    with ZipFile(tmp_path / f"LLM2Bio-{key.upper()}-input.zip") as archive:
        assert archive.testzip() is None
        assert archive.namelist() == ["prompt.txt", *sorted(f.name for f in folder.glob("*.png"))]
        for name in archive.namelist():
            assert archive.read(name) == (folder / name).read_bytes()


def test_complete_input_download(tmp_path):
    subprocess.run([sys.executable, str(ROOT / "scripts/pack_input.py"), "all", "--out", str(tmp_path)],
                   check=True)
    names = [f"{k}/{f.name}" for k in CODES for f in
             [DOCS / "inputs" / k / "prompt.txt", *sorted((DOCS / "inputs" / k).glob("*.png"))]]
    with ZipFile(tmp_path / "LLM2Bio-38-Input-Examples.zip") as archive:
        assert archive.testzip() is None
        assert len(names) == 133
        assert archive.namelist() == names


def test_metric_edge_cases():
    assert reduce_group("cosine", [0, 0], [1, 1]) == 0
    assert reduce_group("circular_mae", [0.98], [0.02]) == pytest.approx(0.04)
    assert reduce_group("balanced_accuracy", [1, 1, 1, 1], [1, 1, 1, 0]) == 0.5
    assert reduce_group("auroc", [0.2, 0.2], [1, 0]) == 0.5
    for args in [
        ("mean", []), ("mean", [True]), ("mean", [float("inf")]), ("mae", [1], []),
        ("f1_binary", [2], [1]), ("balanced_accuracy", [0.3, 0], [0, 1]),
        ("auroc", [0, 1], [1, 1]), ("circular_mae", [-1], [0.2]), ("unknown", [1], [1]),
    ]:
        with pytest.raises(ValueError):
            reduce_group(*args)
