import json
from pathlib import Path

import pytest

from .recipe import baseline, prepare, score


def test_reference_and_panel():
    ex = json.loads(Path(__file__).with_name("example.json").read_text())
    data = ex["data"]
    assert baseline(data)["fractions"][0][0] == pytest.approx(4.5 / 7)
    del data["means"]
    assert "means" not in prepare(data)["inputs"]
    assert baseline(data)["fractions"][0][0] == pytest.approx(9 / 12)
    assert score(ex["reference"], ex["prediction"])["mean_tv"] == pytest.approx(1 / 8)


def test_zero_and_ties():
    y = {"fractions": [[4, 4, 0, 0]]}
    result = score(y, {"fractions": [[0] * 4]})
    assert result["dominant"] == 0.5
    assert result["pearson"] == {}
    for bad in ({}, {"fractions": [[-1, 0, 0, 1]]}, {"fractions": [[1] * 4] * 2}):
        with pytest.raises(ValueError):
            score(y, bad)
