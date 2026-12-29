"""Predict held-out cortical layer effects from discovery maps."""

import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import spearmanr


def _maps(data):
    sections = data.get("sections")
    if not sections:
        raise ValueError("Supply discovery sections")
    width = None
    for section in sections:
        xy = np.asarray(section.get("xy"), float)
        x = np.asarray(section.get("expression"), float)
        if (x.ndim != 2 or min(x.shape) < 2 or xy.shape != (len(x), 2)
                or not np.isfinite(x).all() or not np.isfinite(xy).all()
                or len(np.unique(xy, axis=0)) != len(x)
                or width not in (None, x.shape[1])):
            raise ValueError("Expected distinct xy and aligned finite expression matrices")
        width = x.shape[1]
        yield xy, x


def prepare(data: dict) -> dict:
    inputs = [{"xy": xy.tolist(), "expression": x.tolist()} for xy, x in _maps(data)]
    return {
        "prompt": "Each row maps a spot to anonymous gene columns shared across sections. "
                  "Predict strength of cortical layer enrichment in independent donors. "
                  "Return scores, one finite number per column, larger for stronger effects.",
        "inputs": inputs,
    }


def baseline(data: dict) -> dict:
    """Mean row-standardized Moran's I across sections."""
    values = []
    for xy, x in _maps(data):
        neighbors = cKDTree(xy).query(xy, k=min(len(x), 7))[1][:, 1:]
        z = x - x.mean(axis=0)
        spatial_lag = sum(z[index] for index in neighbors.T) / neighbors.shape[1]
        total = (z ** 2).sum(axis=0)
        values.append(np.divide((z * spatial_lag).sum(axis=0), total,
                                out=np.zeros_like(total), where=total > 0))
    return {"scores": np.mean(values, axis=0).tolist()}


def layer_eta2(expression, layers):
    """Single validation section. Exclude unlabeled spots."""
    x = np.asarray(expression, float)
    labels = np.asarray(layers, object)
    if x.ndim != 2 or labels.shape != (len(x),) or not np.isfinite(x).all():
        raise ValueError("Invalid validation section")
    keep = np.array([v is not None and v != "" for v in labels], dtype=bool)
    labels, x = labels[keep], x[keep]
    if len(set(labels)) < 2:
        raise ValueError("Need at least two annotated layers")
    z = x - x.mean(axis=0)
    between = sum((labels == k).sum() * z[labels == k].mean(axis=0) ** 2
                  for k in set(labels))
    return np.clip(between / np.maximum((z ** 2).sum(axis=0), 1e-12), 0, 1).tolist()


def score(reference: dict, prediction: dict) -> dict:
    y = np.asarray(reference.get("eta2"), float)
    p = np.asarray(prediction.get("scores"), float)
    if (y.ndim != 1 or y.size < 2 or y.shape != p.shape or not np.isfinite(p).all()
            or not ((0 <= y) & (y <= 1)).all()):
        raise ValueError("Expected aligned eta2 in [0,1] and finite scores")
    k = min(10, len(y))
    hits = set(np.argsort(-p, kind="stable")[:k]) & set(np.argsort(-y, kind="stable")[:k])
    result = {"top_k": k, "hits": len(hits),
              "spearman": float(spearmanr(y, p).statistic) if np.ptp(y) and np.ptp(p) else None}
    if "pairs" in reference:
        pairs = np.asarray(reference["pairs"])
        if (pairs.ndim != 2 or pairs.shape[1] != 2 or pairs.dtype.kind not in "iu"
                or pairs.min() < 0 or pairs.max() >= len(y) or np.any(pairs[:, 0] == pairs[:, 1])):
            raise ValueError("Expected pairs of distinct zero-based gene indices")
        left, right = pairs.T
        agreement = np.sign(y[left] - y[right]) * np.sign(p[left] - p[right])
        result["pair_accuracy"] = float((1 + agreement.mean()) / 2)
    return result
