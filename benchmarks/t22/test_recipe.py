import json
from pathlib import Path

import pytest

from .recipe import baseline, prepare, score


def test_hidden_detection():
    ex = json.loads(Path(__file__).with_name("example.json").read_text())
    data = dict(ex["data"], total=[99]*4, **ex["reference"])
    assert set(prepare(data)["inputs"]) == {"area", "guide", "markers", "targets"}
    perfect = [[int(v > 0) for v in row] for row in data["counts"]]
    metrics = score(data, {"probabilities": perfect})["macro"]
    assert metrics["auc"] == metrics["ap"] == 1 and metrics["brier"] == 0
    assert score(data, baseline(data))["macro"]["auc"] > 0.5
    with pytest.raises(ValueError):
        score(data, {"probabilities": [[2]*4]*4})


def test_table_and_constant_labels():
    data = dict(area=[10], guide=[[0]*8],
                table=dict(threshold=[10, 12, 15], probability=[[0]*4]+[[1]*4]*3))
    m = score({"counts": [[0]*4]}, baseline(data))["macro"]
    assert m["brier"] == 0 and m["auc"] is None and m["ap"] is None
