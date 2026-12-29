import json
from pathlib import Path

import pytest

from .recipe import baseline, prepare, score


def example():
    return json.loads(Path(__file__).with_name("example.json").read_text())


def test_round_trip():
    case = example()
    data = case["data"]
    question = prepare(data)
    assert question == prepare({**data, **case["reference"]})
    result = score(case["reference"], case["prediction"])
    control = score(case["reference"], baseline(data))
    json.dumps([question, result, control], allow_nan=False)
    assert result["macro_f1"] == 0.4


def test_bad_prediction():
    for p in ({}, {"scores": [float("nan"), 2]}):
        with pytest.raises(ValueError):
            score(example()["reference"], p)


def test_threshold():
    labels = [[1, 0, 0, 0, 1]]
    result = score({"labels": labels}, {"scores": [[50, 49, 0, 0, 50]]})
    assert result["exact_match"] == 1
    assert result["macro_auroc"] is None
