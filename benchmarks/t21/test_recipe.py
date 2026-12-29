import json
from pathlib import Path

import numpy as np
import pytest

from .osm import split
from .recipe import baseline, prepare, score


def test_allocation():
    ex = json.loads(Path(__file__).with_name("example.json").read_text())
    ref = ex["reference"]
    assert "counts" not in prepare({**ex["data"], **ref})["inputs"]
    assert score(ref, {"weights": ref["counts"]})["macro_genes"]["skill"] == 1
    flat = score(ref, {"weights": np.zeros((1, 4, 4))})["macro_genes"]
    assert flat["direction"] == 0.5 and flat["skill"] == 0
    assert score(ref, baseline(ex["data"]))["macro_genes"]["top1"] == 1
    with pytest.raises(ValueError):
        score(ref, {})


def test_grid_and_pair():
    x = dict(mode="A", region=np.full((1, 5, 3, 3), 4))
    assert baseline(x)["weights"] == [[[4]*4]*5]
    x["density"] = [[3, 1, 0, 0]]
    assert baseline(x)["weights"] == [[[3, 1, 0, 0]]*4]
    tiles = np.zeros((1, 2, 2, 2, 3))
    tiles[:, 1] = 255
    w = baseline(dict(mode="B", total=[[1]*5], tiles=tiles))
    assert score({"counts": [[[1, 0]]*5]}, w)["macro_genes"]["skill"] == 1
    assert score({"counts": [[[0, 0]]*5]}, w)["macro_genes"]["skill"] is None


def test_duplicate_coordinates():
    xy = [[1, 2], [3, 4], [3, 4], [6, 7], [8, 9]]
    counts = np.ones((5, 12))
    (grid, _), (cells, _) = split(xy, [10]*5, counts)
    assert grid["total"] == [[4]*4] and len(cells["area"]) == 4
    counts[2, 3] += 1
    with pytest.raises(ValueError):
        split(xy, [10]*5, counts)
