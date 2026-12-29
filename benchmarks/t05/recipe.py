"""Rank four within-section expression profiles for each H&E window."""

import numpy as np

from .images import crops, darkness

MODULES = ["Epithelium", "Stroma", "Immune", "Adipose",
           "Vascular", "Myeloid", "Plasma", "Cycling"]
OPTIONS = "ABCD"


def prepare(data: dict) -> dict:
    tiles = crops(data.get("rgb"))
    x = np.asarray(data.get("profiles"))
    if (x.shape != (len(tiles), 4, len(MODULES))
            or x.dtype.kind not in "iuf" or not np.isfinite(x).all()):
        raise ValueError("Expected four finite eight-module vectors per crop")
    return {
        "prompt": "Match each breast H&E RGB crop to one expression profile. "
                  "Use cell density, epithelial nests, lymphocytes, collagen and fat. "
                  "Profiles are within-section module z-scores. Rank A-D independently "
                  "for each crop. Return rankings as a list of strings, best first.",
        "inputs": {"modules": MODULES.copy(), "cases": [
            {"rgb": tile, "options": dict(zip(OPTIONS, profiles))}
            for tile, profiles in zip(tiles, x.tolist())
        ]},
    }


def baseline(data: dict) -> dict:
    """Compare relative staining density with a cellularity proxy."""
    prepare(data)
    x = np.asarray(data["profiles"], float)
    cellularity = (x[:, :, 0] + x[:, :, 2]) / 2 - x[:, :, 3]
    stain = darkness(data["rgb"])
    z = (stain - stain.mean()) / max(stain.std(), 1e-12)
    # Estimate the scale using available candidates, including repeats.
    density = (cellularity - cellularity.mean()) / max(cellularity.std(), 1e-12)
    order = np.argsort(abs(z[:, None] - density), axis=1, kind="stable")
    return {"rankings": ["".join(OPTIONS[k] for k in row) for row in order]}


def score(reference: dict, prediction: dict) -> dict:
    truth = reference.get("answers")
    ranks = prediction.get("rankings")
    if (not isinstance(truth, list) or not truth
            or any(a not in list(OPTIONS) for a in truth)):
        raise ValueError("Expected one correct letter per crop")
    if (not isinstance(ranks, list) or len(ranks) != len(truth)
            or any(not isinstance(r, str) or sorted(r) != list(OPTIONS) for r in ranks)):
        raise ValueError("Each ranking must be a permutation of ABCD")
    positions = np.array([r.index(a) + 1 for r, a in zip(ranks, truth)])
    return {"accuracy": float(np.mean(positions == 1)), "mrr": float(np.mean(1 / positions))}
