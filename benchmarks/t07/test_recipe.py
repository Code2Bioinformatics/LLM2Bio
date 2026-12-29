import json
from pathlib import Path

import numpy as np

from .recipe import baseline, prepare, score


def test_circular():
    ref = {"phase": [1, 0.98, 0], "donors": ["a", "a", "b"]}
    result = score(ref, {"phase": [0, 0.02, None]})
    assert result["invalid"] == 1
    assert np.isclose(result["donor_mae"], 0.26)
    assert np.isclose(result["circular_mae"], 0.18)


def test_panel():
    case = json.loads(Path(__file__).with_name("example.json").read_text())
    assert "donors" not in str(prepare(case["data"]))
    assert score(case["reference"], baseline(case["data"]))["invalid"] == 0
