import json
from pathlib import Path

import pytest

from .recipe import baseline, prepare, score


def test_section():
    case = json.loads(Path(__file__).with_name("example.json").read_text())
    data, reference, prediction = (case[key] for key in ("data", "reference", "prediction"))
    question = prepare(data)
    assert prepare(dict(data, labels=["secret"])) == question
    result = score(reference, prediction)
    json.dumps([question, result, score(reference, baseline(data))], allow_nan=False)
    with pytest.raises(ValueError):
        score(reference, {})
    assert result["ari"] == 1
    reference["xy"][2][1] = 500
    edge = score(reference, prediction)
    assert edge["overlap"] == 1 and edge["named_accuracy"] == 1
