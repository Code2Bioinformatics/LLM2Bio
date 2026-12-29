import json
from pathlib import Path

import pytest

from .recipe import baseline, prepare, score


def test_neighbors_and_positions():
    case = json.loads(Path(__file__).with_name("example.json").read_text())
    ref, data = case["reference"], case["data"]
    result = score(ref, case["prediction"])
    assert result["tau"] == pytest.approx(2 / 3)
    assert result["adjacent"] == pytest.approx(2 / 3)
    assert result["exact_edge"] == 0
    assert result["position_mae_mm"] == pytest.approx(0.2)
    assert prepare(dict(data, **ref))["inputs"] == data
    json.dumps(score(ref, baseline(data)), allow_nan=False)


def test_reversal_and_missing():
    ref = {"order": ["a", "b", "c"]}
    result = score(ref, {"order": ["c", "b", "a"]})
    assert result["tau"] == -1 and result["abs_edge"] == 1
    assert result["exact_edge"] == 0
    for ids in ([], ["a", "b"], ["a", "a", "b"]):
        with pytest.raises(ValueError):
            score(ref, {"order": ids})

