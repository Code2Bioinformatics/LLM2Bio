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
    assert result["auroc"] == 0.75
    assert result["ap"] == pytest.approx(5 / 6)
    with pytest.raises(ValueError):
        score({"tls": [1, 1]}, {"scores": [0, 90]})


def test_neighborhoods():
    from .recipe import neighborhood_features

    features = neighborhood_features([[i, 0] for i in range(20)],
                                     [[i] * 8 for i in range(20)], [0, 19])
    assert features[0][2][0] < 0 < features[1][2][0]
