import json
from pathlib import Path

import pytest

from .recipe import baseline, prepare, score, layer_eta2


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
    assert result["pair_accuracy"] == control["pair_accuracy"] == 1


def test_bad_prediction():
    for p in ({}, {"scores": [float("nan"), 2]}):
        with pytest.raises(ValueError):
            score(example()["reference"], p)


def test_layers_and_ties():
    assert layer_eta2([[1, 0], [3, 0], [8, 8]], ["L1", "WM", ""]) == [1, 0]
    result = score(example()["reference"], {"scores": [1, 1]})
    assert result["pair_accuracy"] == 0.5
    assert result["spearman"] is None
