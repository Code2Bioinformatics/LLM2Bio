"""Infer cell progression from positive-expression percentiles and detection."""

from itertools import combinations

import numpy as np
from scipy.stats import kendalltau, rankdata, spearmanr


def _features(data):
    x = np.asarray(data.get("expression"))
    if (x.ndim != 2 or not x.size or x.dtype.kind not in "iuf"
            or not np.isfinite(x).all() or x.min() < 0):
        raise ValueError("Expected a nonnegative finite cells by markers matrix.")
    groups = data.get("groups")
    if (not isinstance(groups, list) or len(groups) != x.shape[1]
            or not all(type(i) is int for i in groups)
            or len(set(groups)) < 2 or sorted(set(groups)) != list(range(len(set(groups))))):
        raise ValueError("Assign each marker a consecutive zero-based stage group.")
    ranks = np.zeros(x.shape)
    for j, values in enumerate(x.T):
        positive = values > 0
        if positive.any():
            ranks[positive, j] = rankdata(values[positive]) / positive.sum()

    if "neighbors" in data:
        neighbors = np.asarray(data["neighbors"])
        if (neighbors.ndim != 2 or not neighbors.size or neighbors.dtype.kind not in "iu"
                or len(neighbors) != len(x) or neighbors.min() < 0 or neighbors.max() >= len(x)
                or any(i not in row or len(set(row)) != len(row)
                       for i, row in enumerate(neighbors))):
            raise ValueError("Use distinct zero-based neighbors including self per cell.")
        ranks = ranks[neighbors].mean(axis=1)

    def aggregate(values):
        return np.column_stack([values[:, groups_array == g].mean(axis=1)
                                for g in range(len(set(groups)))])

    groups_array = np.array(groups)
    return aggregate(ranks), aggregate(x > 0)


def prepare(data: dict) -> dict:
    ranks, detection = _features(data)
    return {
        "prompt": "Estimate developmental progression per cell. Marker groups run "
                  "from early to late. Each row contains [positive-expression "
                  "percentile, detection fraction] per group on a 0 to 1 scale. "
                  "Zero expression contributes zero before averaging. "
                  "Return JSON with scores, one integer per row in input order "
                  "from 0 (early) to 100 (late). Ties are allowed.",
        "inputs": {"cells": np.stack((ranks, detection), axis=-1).round(5).tolist(),
                   "neighbor_averaged_percentiles": "neighbors" in data},
    }


def baseline(data: dict) -> dict:
    """Marker-weighted stage estimate with a uniform group pseudocount."""
    ranks, _ = _features(data)
    n = ranks.shape[1]
    positions = {3: [0, .4, 1], 4: [0, .3, .55, 1]}.get(n, np.linspace(0, 1, n))
    weights = ranks + .02
    value = (weights @ positions) / weights.sum(axis=1)
    return {"scores": np.rint(100 * value).astype(int).tolist()}


def score(reference: dict, prediction: dict) -> dict:
    stages, scores = reference.get("stages"), prediction.get("scores")
    if (not isinstance(stages, list) or not all(type(s) is int for s in stages)
            or len(set(stages)) < 2):
        raise ValueError("Provide at least two distinct integer stages.")
    if (not isinstance(scores, list) or len(scores) != len(stages)
            or not all(type(s) is int and 0 <= s <= 100 for s in scores)):
        raise ValueError("Provide one integer score from 0 to 100 per cell.")
    h, v = np.asarray(stages), np.asarray(scores)
    levels = sorted(set(stages))
    # A histogram avoids constructing a quadratic cell comparison matrix.
    counts = [np.bincount(v[h == stage], minlength=101) for stage in levels]
    correct, total, adjacent = 0., 0, []
    for i, j in combinations(range(len(levels)), 2):
        a, b = counts[i], counts[j]
        wins = float(b @ (a.cumsum() - .5 * a))
        size = int(a.sum()) * int(b.sum())
        if j == i + 1:
            adjacent.append(wins / size)
        correct += wins
        total += size
    constant = len(set(scores)) == 1
    return {"n": len(v), "tau": 0. if constant else float(kendalltau(h, v).statistic),
            "rho": 0. if constant else float(spearmanr(h, v).statistic),
            "pairs": correct / total, "n_pairs": total, "adj": adjacent,
            "macro_adj": float(np.mean(adjacent))}
