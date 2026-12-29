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
    assert result == {"accuracy": 0.5, "mrr": 0.75}
    with pytest.raises(ValueError):
        score(ref, {"rankings": ["ABCC", "BCDA"]})
