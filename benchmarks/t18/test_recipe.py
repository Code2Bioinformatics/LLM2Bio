import json
from pathlib import Path

import numpy as np
import pytest

from .recipe import baseline, prepare, score


def test_unequal_distances():
    case = json.loads(Path(__file__).with_name("example.json").read_text())
    data, ref = case["data"], case["reference"]
    assert prepare(dict(data, answer=ref))["inputs"] == data
    pred = baseline(data)
    np.testing.assert_allclose(pred["maps"]["counts"], ref["maps"]["counts"])
    assert score(ref, pred)["mean_js_distance"] < 1e-7
    assert score(ref, case["prediction"])["mean_js_distance"] > 0
    with pytest.raises(ValueError):
        score(ref, {"maps": {"counts": [[[0]]]}})


def test_atlas():
    brain, region = [[1, 1], [0, 1]], [[1, 0], [0, 0]]
    data = {"anchor_mm": [0, 2], "target_mm": [1],
            "maps": {"Brain": [brain, brain], "TH": [region, region]}}
    pred = baseline(data)
    assert score({"maps": {"Brain": [brain], "TH": [region]}}, pred)["macro_internal"] == 1
    with pytest.raises(ValueError):
        prepare(dict(data, target_mm=[2]))

