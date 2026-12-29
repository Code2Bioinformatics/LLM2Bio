import json
from pathlib import Path

import pytest

from .recipe import baseline, prepare, score


def test_example():
    example = json.loads(Path(__file__).with_name("example.json").read_text())
    data, ref = example["data"], example["reference"]
    assert prepare({**data, **ref}) == prepare(data)
    result = score(ref, example["prediction"])
    json.dumps([prepare(data), result, score(ref, baseline(data))], allow_nan=False)
    with pytest.raises(ValueError):
        score(ref, {})
    assert result["pearson"] > 0.8
    assert score(ref, {"scores": [[50] * 8] * 3})["pearson"] == 0
    with pytest.raises(ValueError):
        score(ref, {"scores": [[101] * 8] * 3})
