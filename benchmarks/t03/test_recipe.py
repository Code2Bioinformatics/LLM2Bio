import json
from pathlib import Path

import pytest

from .recipe import baseline, prepare, score


EXAMPLE = json.loads(Path(__file__).with_name("example.json").read_text(encoding="ascii"))
REF = EXAMPLE["reference"]
DATA = EXAMPLE["data"]


def test_synthetic():
    assert set(prepare(dict(DATA, forward=REF["forward"]))["inputs"]) == {"A", "B"}
    assert score(REF, EXAMPLE["prediction"])["rmse"] == 0
    assert score(REF, baseline(DATA))["rmse"] < 0.01
    inverse = dict(angle=270, scale=0.5, dx=0, dy=5)
    rotated = dict(REF, forward=dict(angle=90, scale=2, dx=10, dy=0))
    assert score(rotated, inverse)["rmse"] < 1e-8


def test_layer_gain_and_tie():
    reference = dict(A=[[0, 0], [2, 0]], A_layers=["I", "II"],
                     B=[[2, 0], [3, 0]], B_layers=["I", None])
    metrics = score(reference, dict(angle=0, scale=1, dx=-1, dy=0))
    assert metrics["gain"] == metrics["within_two_and_same"] == 1
    assert metrics["n"] == 1


def test_scale_with_different_spot_counts():
    # B samples each of the four marker locations twice, one unit either side.
    offsets = [(850, 0), (-850, 0), (0, 850), (0, -850)]
    fixed, moving = [], []
    for i, (x, y) in enumerate(offsets):
        marker = [int(j == i) for j in range(4)]
        fixed.append([500 + x, 500 + y, *marker])
        for shift in (-1, 1):
            moving.append([500 + x / 1.3 + shift, 500 + y / 1.3, *marker])
    fitted = baseline({"A": fixed, "B": moving})
    assert fitted["scale"] == pytest.approx(1.3, abs=1e-3)


@pytest.mark.parametrize("prediction", [{}, dict(EXAMPLE["prediction"], scale=0),
                                         dict(EXAMPLE["prediction"], dx=float("nan"))])
def test_invalid(prediction):
    with pytest.raises(ValueError):
        score(REF, prediction)
