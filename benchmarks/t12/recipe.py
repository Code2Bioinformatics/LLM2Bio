"""Predict replicated time effects from anonymous expression profiles."""

import numpy as np
from scipy.stats import spearmanr


def _profiles(data):
    x = np.asarray(data.get("expression"), float)
    t = np.asarray(data.get("time"), float)
    if (x.ndim != 2 or min(x.shape) < 2 or t.shape != (len(x),)
            or not np.isfinite(x).all() or not np.isfinite(t).all()
            or len(np.unique(t)) < 2):
        raise ValueError("Need finite observations by genes and at least two time points")
    if "blocks" in data:
        blocks = np.asarray(data["blocks"])
        if blocks.shape != t.shape or blocks.dtype.kind not in "iuU":
            raise ValueError("Expected one block ID per observation")
        x = x.copy()
        for block in np.unique(blocks):
            mask = blocks == block
            if not np.array_equal(np.sort(t[mask]), np.unique(t)):
                raise ValueError("Each donor needs one observation at every time")
            x[mask] -= x[mask].mean(axis=0)
    return x, t


def prepare(data: dict) -> dict:
    x, t = _profiles(data)
    rows = []
    for time in np.unique(t):
        group = x[t == time]
        rows.append({"time": float(time), "n": len(group),
                     "mean": group.mean(axis=0).tolist(),
                     "sd_population": group.std(axis=0).tolist()})
    return {
        "prompt": "Columns are anonymous genes in fixed order. Estimate the percentage "
                  "of expression variance explained by time in a new sample. "
                  "Return scores in [0,100], one per gene.",
        "inputs": {"donor_centered": "blocks" in data, "groups": rows},
    }


def eta2(data: dict) -> list:
    """Apply separately to discovery or validation observations."""
    x, t = _profiles(data)
    z = x - x.mean(axis=0)
    between = sum((t == time).sum() * z[t == time].mean(axis=0) ** 2
                  for time in np.unique(t))
    return np.clip(between / np.maximum((z ** 2).sum(axis=0), 1e-16), 0, 1).tolist()


def baseline(data: dict) -> dict:
    return {"scores": [100 * value for value in eta2(data)]}


def _top_weights(values, k):
    cutoff = np.sort(values)[-k]
    above = values > cutoff
    tied = values == cutoff
    return above.astype(float) + tied * ((k - above.sum()) / tied.sum())


def score(reference: dict, prediction: dict) -> dict:
    y = np.asarray(reference.get("eta2"), float)
    p = np.asarray(prediction.get("scores"), float)
    if (y.ndim != 1 or y.size < 2 or p.shape != y.shape
            or not ((0 <= y) & (y <= 1)).all() or not ((0 <= p) & (p <= 100)).all()):
        raise ValueError("Expected aligned eta2 in [0,1] and scores in [0,100]")
    k = min(len(y), 10)
    return {
        "spearman": float(spearmanr(y, p).statistic) if np.ptp(y) and np.ptp(p) else None,
        "top_k": k,
        "hits": float(_top_weights(p, k) @ _top_weights(y, k)),
        "mae_percentage_points": float(np.abs(100 * y - p).mean()),
    }
