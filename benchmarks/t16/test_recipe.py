import json
from pathlib import Path

import pytest

from .recipe import baseline, prepare, score, warp


def test_section():
    case = json.loads(Path(__file__).with_name("example.json").read_text())
    data, reference, prediction = (case[key] for key in ("data", "reference", "prediction"))
    question = prepare(data)
    assert prepare(dict(data, labels=["secret"])) == question
    result = score(reference, prediction)
    json.dumps([question, result, score(reference, baseline(data))], allow_nan=False)
    with pytest.raises(ValueError):
        score(reference, {})
    assert result["accuracy"] == 1
    assert score(reference, {"choice": "B"})["accuracy"] == 0
    assert warp(data["xy"], data["A"], 0, 0, 0) == data["A"]
