import json
from pathlib import Path

import pytest

from .recipe import baseline, prepare, score, simulate, split_tiles, terminal_reference


def test_terminal():
    ex = json.loads(Path(__file__).with_name("example.json").read_text())
    data = ex["data"]
    y = terminal_reference(data, ["Pre-endocrine"] * 2 + ["Alpha", "Beta"])
    assert score(y, baseline(data))["mean_cosine"] == pytest.approx(1)
    assert baseline(data)["vectors"] == [[2, -2], [-2, 2]]
    assert score(y, {"vectors": [[0, 0]] * 2})["sign_accuracy"] == 0.5
    for bad in ({}, {"vectors": [[1]]}, {"vectors": [[0, 3]] * 2}):
        with pytest.raises(ValueError):
            score(y, bad)


def test_sim_and_split():
    data, y = simulate()
    data["mode"] = "local"
    rows = prepare(data)["inputs"]["rows"]
    assert (len(rows), len(rows[0]), len(rows[0][0])) == (12, 8, 5)
    json.dumps(score(y, baseline(data)), allow_nan=False)
    a, b = split_tiles({"s": [[0, 40], [0, 2]], "u": [[0, 5], [0, 60]]})
    assert prepare(a)["inputs"]["rows"][0][0] == [0, 0]
    assert b["vectors"][0][0] == 0
    assert score(b, baseline(a))["mean_cosine"] == pytest.approx(1)

