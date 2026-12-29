import json
from pathlib import Path

from .recipe import baseline, prepare, score


def test_mask_and_invalid():
    case = json.loads(Path(__file__).with_name("example.json").read_text())
    assert "INS" not in prepare(case["data"])["inputs"]["columns"]
    assert score(case["reference"], baseline(case["data"]))["accuracy"] == 1
    assert score(case["reference"], case["prediction"])["accuracy"] == 0.75
    assert score(case["reference"], {"labels": [None] * 4})["invalid"] == 4


def test_immune():
    data = {"tissue": "immune", "genes": ["CD79A", "LYZ", "CD3E", "GNLY"],
            "expression": [[0, 0, 3, 1]]}
    assert baseline(data) == {"labels": ["T"]}
    assert "groups" not in prepare(data)["inputs"]
