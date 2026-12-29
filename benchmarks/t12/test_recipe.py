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
    assert result["mae_percentage_points"] == 5


def test_bad_prediction():
    for p in ({}, {"scores": [float("nan"), 2]}):
        with pytest.raises(ValueError):
            score(example()["reference"], p)


def test_donor_centering():
    data = example()["data"]
    assert baseline(data)["scores"] == [100, 0]
    data["blocks"] = [1, 2, 1, 2]
    with pytest.raises(ValueError):
        prepare(data)
