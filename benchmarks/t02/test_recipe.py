import json
from pathlib import Path

import pytest

from .recipe import baseline, prepare, score


def test_progression():
    case = json.loads(Path(__file__).with_name("example.json").read_text())
    data = case["data"]
    assert score(case["reference"], baseline(data))["pairs"] == 1
    data.update(neighbors=[[0, 2], [1, 3], [2, 0], [3, 1]], stages=[2, 0, 1, 0])
    task = prepare(data)
    assert "stages" not in task["inputs"]
    assert task["inputs"]["cells"][0][0] == [0.16667, 0.0]


def test_ties():
    ref = {"stages": [0, 0, 1, 2]}
    result = score(ref, {"scores": [0, 1, 1, 2]})
    assert result["adj"] == [.75, 1.] and result["pairs"] == .9
    constant = score(ref, {"scores": [3] * 4})
    assert constant["tau"] == constant["rho"] == 0
    assert constant["macro_adj"] == .5


@pytest.mark.parametrize("invalid", [[], [0, 101], [False, 1], [1., 2.]])
def test_invalid(invalid):
    with pytest.raises(ValueError):
        score({"stages": [0, 1]}, {"scores": invalid})
