import json
from pathlib import Path

import pytest

from .recipe import baseline, prepare, score


def test_asymmetry():
    case = json.loads(Path(__file__).with_name("example.json").read_text())
    data = case["data"]
    data["slices"][0]["day"] = 10
    table = prepare(data)
    assert "day" not in json.dumps(table)
    assert table["inputs"]["slices"]["A"][0] == [0, 1, 1, 0, 100, 1]
    assert baseline(data) == case["reference"]
    result = score(case["reference"], case["prediction"])
    assert result["accuracy"] == 2 / 3 and result["tau"] == 1 / 3


@pytest.mark.parametrize("bad", [{}, {"order": "ABB"}, {"order": "AB"}])
def test_invalid(bad):
    with pytest.raises(ValueError):
        score({"order": "ABC"}, bad)
