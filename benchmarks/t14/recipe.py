"""Spot-level layer calls with optional section context."""

import numpy as np
from scipy.spatial import cKDTree
from sklearn.metrics import f1_score

from ..t04.spatial import layers, points, scale, smooth

MODULES = [group.split() for group in (
    "RORB IL1RAPL2 SCN4B", "MBP MOBP PLP1", "RELN LAMP5 AQP4",
    "PCP4 BCL11B FEZF2", "CUX2 CARTPT HPCAL1", "TLE4 FOXP2 SYT6", "FREM3 NEFH CUX1")]
LOCAL = "MBP AQP4 RORB HPCAL1 PCP4 TLE4 FREM3 CUX2".split()
GENES = sum(MODULES, [])
ALIASES = ["L4", "WM", "L1", "L5", "L2", "L6", "L3"]


def prepare(data: dict) -> dict:
    xy = points(data["xy"], minimum=7)
    ids = data["targets"]
    if (not ids or any(type(i) is not int or not 0 <= i < len(xy) for i in ids)
            or len(set(ids)) != len(ids)):
        raise ValueError("Expected distinct zero-based target indices")
    expr = np.asarray(data["expression"], float)
    sm = smooth(xy, expr, len(GENES))
    centered = (sm - sm.mean(0)) / np.maximum(sm.std(0), 1e-12)
    modules = np.rint(100 * scale(centered.reshape(-1, 7, 3).mean(2))).astype(int)
    local = expr[:, [GENES.index(g) for g in LOCAL]]
    neighbors = cKDTree(xy).query(xy[ids], k=7)[1][:, 1:]
    inputs = {
        "layers": layers(data["layers"]), "modules": MODULES, "local_genes": LOCAL,
        "xy": xy[ids].tolist(), "scores": modules[ids].tolist(),
        "local": local[ids].round(3).tolist(),
        "nearby": local[neighbors].mean(axis=1).round(3).tolist(),
    }
    if "pcs" in data:
        inputs["section"] = {"xy": xy.tolist(), "scores": modules.tolist(),
                             "pcs": scale(smooth(xy, data["pcs"], 3)).round(5).tolist()}
    return {
        "prompt": "Assign one cortical layer per target in xy order. x right, y down. "
                  "Orientation unknown. L1 to L6 run superficial to deep, then white "
                  "matter (WM). Scores are smoothed and scaled within each gene module "
                  "(0-100). Local log expression and six-neighbor means follow local_genes. "
                  "Return a JSON object with labels, an array of allowed layer names. "
                  "Repeats are allowed.",
        "inputs": inputs,
    }


def baseline(data: dict) -> dict:
    table = prepare(data)["inputs"]
    keep = [i for i, name in enumerate(ALIASES) if name in table["layers"]]
    return {"labels": [ALIASES[max(keep, key=row.__getitem__)] for row in table["scores"]]}


def score(reference: dict, prediction: dict) -> dict:
    names = layers(reference["layers"])
    y = reference["labels"]
    z = prediction.get("labels") if isinstance(prediction, dict) else None
    if (not isinstance(z, list) or not y or len(z) != len(y)
            or any(label not in names for label in y + z)):
        raise ValueError("Expected an allowed layer per target")
    per_layer = f1_score(y, z, labels=names, average=None, zero_division=0)
    return {"macro_f1": float(per_layer.mean()), "by_class_f1": dict(zip(names, per_layer.tolist())),
            "accuracy": float(np.mean(np.equal(y, z))), "correct": int(sum(np.equal(y, z)))}
