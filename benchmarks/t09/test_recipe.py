import json
from pathlib import Path

from .recipe import baseline, prepare, score


def test_modes():
    case = json.loads(Path(__file__).with_name("example.json").read_text())
    data = case["data"]
    assert prepare(data)["inputs"]["rows"][0]["cells"] == 2
    assert "cells" not in prepare(dict(data, mode="one"))["inputs"]["rows"][0]
    result = score(case["reference"], baseline(data))
    assert result == {"spearman": 1.0, "auroc": 1.0, "n_auc": 2}


def test_ties():
    result = score({"descendants": [[4, 2], [0, 6]]}, {"percent": [50, 50]})
    assert result["spearman"] is None
    assert result["auroc"] == 0.5
