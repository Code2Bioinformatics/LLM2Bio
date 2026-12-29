"""Synthetic checks for visibility, normalization, timing and validation."""

import json
from pathlib import Path

import pytest

from .recipe import baseline, prepare, score


def example():
    return json.loads(Path(__file__).with_name("example.json").read_text())


def test_conditioning():
    obj = example()
    data = obj["data"]
    data["target_cells"]["20"] = [[1, 1]]
    assert prepare(data)["inputs"]["target_cells"].keys() == set(data["targets"])
    data["mode"] = "E"
    assert "target_cells" not in prepare(data)["inputs"]
    assert prepare(data)["inputs"]["anchors"]["2"]["rate"] == [[85, 115], [130, 70]]
    reference = obj["reference"]
    perfect = {"5": [[90, 110], [120, 80]], "10": [[100, 100], [100, 100]],
               "15": [[130, 70], [90, 110]]}
    for mode in ("E", "H"):
        reference["mode"] = mode
        result = score(reference, perfect)
        assert result["mean"]["js_distance"] == pytest.approx(0)
        assert result["timing"]["clock_rank"] == 1
        assert result["timing"]["change_cosine"] == pytest.approx(1)
        null = score(reference, baseline(data, "constant"))
        assert null["timing"]["change_cosine"] is None
        assert null["timing"]["best_ties"] == 6


def test_mass():
    data = {"mode": "mass", "channel": "cells", "targets": ["3", "8"],
            "anchors": {"2": {"mass": [[2, 0]]}, "6": {"mass": [[0, 3]]}}}
    assert baseline(data) == {"3": [[7500, 2500]], "8": [[0, 10000]]}
    ref = {"mode": "mass", "frames": {"3": {"mass": [[1, 0]]}}}
    result = score(ref, {"3": [[0, 1]]})["mean"]
    assert result["js_distance"] == pytest.approx(1)
    assert result["injured_mass_error"] == 1
    assert result["centroid_error"] == 0.5


@pytest.mark.parametrize("bad", [None, [[1, 2]], [[0, 0], [0, 0]], [[1, 1], [1, -1]]])
def test_bad_prediction(bad):
    obj = example()
    obj["prediction"]["10"] = bad
    with pytest.raises(ValueError):
        score(obj["reference"], obj["prediction"])
