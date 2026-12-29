"""Evaluate relative gene expression inferred from breast H&E."""

import numpy as np
from scipy.stats import rankdata

from ..t05.images import crops, darkness

GENES = ["EPCAM", "KRT19", "COL1A1", "DCN", "PTPRC", "CD3D", "ADIPOQ", "PLIN1"]


def prepare(data: dict) -> dict:
    return {
        "prompt": "Estimate relative RNA expression in each breast H&E RGB crop. "
                  "Consider epithelial, stromal, immune and adipose morphology. "
                  "Return scores as one row per crop in the given gene order. "
                  "Use 0 (very low) to 100 (very high) consistently within each gene.",
        "inputs": {"rgb": crops(data.get("rgb")), "genes": GENES.copy()},
    }


def baseline(data: dict) -> dict:
    """Single stain-density control, identical across all genes."""
    d = darkness(data.get("rgb"))
    return {"scores": np.repeat(100 * d[:, None], len(GENES), axis=1).tolist()}


def _correlation(y, x):
    def standardize(a):
        sd = a.std(axis=0)
        return np.divide(a - a.mean(axis=0), sd, out=np.zeros_like(a), where=sd > 1e-12)

    valid = y.std(axis=0) > 1e-12
    if not valid.any():
        return None
    r = (standardize(y) * standardize(x)).mean(axis=0)
    return float(np.clip(r[valid].mean(), -1, 1))


def score(reference: dict, prediction: dict) -> dict:
    y = np.asarray(reference.get("expression"))
    x = np.asarray(prediction.get("scores"))
    if (y.ndim != 2 or not y.size or y.shape[1] != len(GENES) or x.shape != y.shape
            or any(a.dtype.kind not in "iuf" or not np.isfinite(a).all() for a in (x, y))
            or x.min() < 0 or x.max() > 100 or y.min() < 0 or y.max() > np.log1p(10000)):
        raise ValueError("Expected aligned N x 8 log1p(CP10K) targets and scores in [0,100]")
    y, x = y.astype(float), x.astype(float)
    pearson = _correlation(y, x)
    if pearson is None:
        raise ValueError("No varying reference gene in this section")
    modules = _correlation(y.reshape(-1, 4, 2).mean(2), x.reshape(-1, 4, 2).mean(2))
    return {"pearson": pearson,
            "spearman": _correlation(rankdata(y, axis=0), rankdata(x, axis=0)),
            "module_pearson": modules}
