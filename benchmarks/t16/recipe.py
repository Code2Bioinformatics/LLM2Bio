"""Compare two smooth cortical partitions with hidden manual annotation."""

import numpy as np
from scipy.spatial import cKDTree
from sklearn.metrics import adjusted_rand_score

from ..t04.spatial import points, scale, smooth


def warp(xy, labels, amplitude, angle, phase, period=1200):
    """Offline distractor generation. Amplitude is measured in spot spacings."""
    xy = points(xy)
    tree = cKDTree(xy)
    spacing = np.median(tree.query(xy, k=2)[0][:, 1])
    direction = np.array([np.cos(angle), np.sin(angle)])
    wave = (xy - 500) @ np.array([-direction[1], direction[0]])
    offset = amplitude * spacing * np.sin(2 * np.pi * wave / period + phase)
    d, idx = tree.query(xy + offset[:, None] * direction, k=min(16, len(xy)))
    weights = np.exp((d[:, :1] ** 2 - d ** 2) / (2 * (1.15 * spacing) ** 2))
    classes, codes = np.unique(labels, return_inverse=True)
    votes = (weights[:, :, None] * (codes[idx, None] == np.arange(len(classes)))).sum(1)
    return classes[votes.argmax(1)].tolist()


def _maps(data, n):
    maps = {k: data[k] for k in "AB"}
    for row in maps.values():
        if (len(row) != n or any(type(v) is not int for v in row) or len(set(row)) < 2):
            raise ValueError("Expected multiple integer regions covering every spot")
    if set(maps["A"]) != set(maps["B"]):
        raise ValueError("Candidates must use the same region codes")
    return maps


def prepare(data: dict) -> dict:
    xy = points(data["xy"])
    panel = scale(smooth(xy, data["features"], 6))
    return {
        "prompt": "Which partition better fits the cortical expression boundaries? "
                  "Each row refers to the same spot across xy, scaled panel, A and B. "
                  "Use the channels in order. Region codes are shared across candidates. "
                  "Return a JSON object with choice equal to A or B.",
        "inputs": {"xy": xy.tolist(), "panel": panel.round(5).tolist(),
                   "channels": ["PC1", "PC2", "PC3", "MBP", "CUX2", "PCP4"],
                   **_maps(data, len(xy))},
    }


def baseline(data: dict) -> dict:
    xy = points(data["xy"])
    near = cKDTree(xy).query(xy, k=min(7, len(xy)))[1][:, 1:]
    maps = _maps(data, len(xy))

    def agreement(side):
        labels = np.asarray(maps[side])
        return np.mean(labels[near] == labels[:, None])

    return {"choice": max(maps, key=agreement)}


def score(reference: dict, prediction: dict) -> dict:
    choice = prediction.get("choice") if isinstance(prediction, dict) else None
    if choice not in ("A", "B"):
        raise ValueError("Expected choice A or B")
    y = reference["labels"]
    maps = _maps(reference, len(y))
    ari = {side: float(adjusted_rand_score(y, row)) for side, row in maps.items()}
    margin = abs(ari["A"] - ari["B"])
    if margin < 0.08:
        raise ValueError("Candidate ARI gap below 0.08")
    return {"accuracy": int(choice == max(ari, key=ari.get)), "ari": ari, "margin": margin}
