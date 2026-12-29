"""Rank regeneration slices from paired regional expression distributions."""

from itertools import combinations
from string import ascii_uppercase

import numpy as np
from scipy.stats import wasserstein_distance


def _side(frame, key):
    x = np.asarray(frame.get(key))
    if (x.ndim != 2 or not x.size or x.dtype.kind not in "iuf"
            or not np.isfinite(x).all() or x.min() < 0 or x.max() > 10):
        raise ValueError("Expected cells by modules of log1p counts per 10000.")
    return x.astype(float)


def prepare(data: dict) -> dict:
    modules = data.get("modules")
    frames = data.get("slices")
    if not isinstance(frames, list) or not 2 <= len(frames) <= 26:
        raise ValueError("Supply 2 to 26 shuffled slices.")
    if (not isinstance(modules, list) or not modules
            or not all(isinstance(m, str) and m.strip() for m in modules)
            or len(set(modules)) != len(modules)):
        raise ValueError("Supply distinct module names.")
    rows = {}
    for label, frame in zip(ascii_uppercase, frames):
        if not isinstance(frame, dict):
            raise ValueError("Expected paired hemispheres.")
        left, right = (_side(frame, k) for k in ("contralateral", "injured"))
        if left.shape[1] != len(modules) or right.shape[1] != len(modules):
            raise ValueError("Module columns do not match.")
        rows[label] = []
        for a, b in zip(left.T, right.T):
            values = (a.mean(), b.mean(), b.mean() - a.mean(),
                      100 * (a > 0).mean(), 100 * (b > 0).mean(),
                      wasserstein_distance(a, b))
            rows[label].append([round(float(v), 1 if i in (3, 4) else 5)
                                for i, v in enumerate(values)])
    return {
        "prompt": "Order axolotl brain slices from earliest to latest after injury. "
                  "Rows follow module order. Delta is injured minus contralateral. "
                  "W1 is the distance between cell distributions. Return JSON "
                  "with order as a string using every slice letter exactly once.",
        "inputs": {"modules": modules, "slices": rows,
                   "columns": ["contralateral_mean", "injured_mean", "delta",
                               "contralateral_positive_pct", "injured_positive_pct", "W1"]},
    }


def baseline(data: dict) -> dict:
    """Assume regional asymmetry declines during recovery."""
    rows = prepare(data)["inputs"]["slices"]
    w = np.array(list(rows.values()))[:, :, -1]
    z = (w - w.mean(axis=0)) / np.maximum(w.std(axis=0), 1e-12)
    order = np.argsort(-z.mean(axis=1), kind="stable")
    return {"order": "".join(ascii_uppercase[i] for i in order)}


def score(reference: dict, prediction: dict) -> dict:
    truth = reference.get("order")
    guess = prediction.get("order")
    if (not isinstance(truth, str) or not 2 <= len(truth) <= 26
            or sorted(truth) != list(ascii_uppercase[:len(truth)])
            or not isinstance(guess, str) or sorted(guess) != sorted(truth)):
        raise ValueError("Expected complete permutations of the same slice letters.")
    pairs = list(combinations(truth, 2))
    right = sum(guess.index(a) < guess.index(b) for a, b in pairs)
    accuracy = right / len(pairs)
    return {"exact": int(guess == truth), "right": right, "total": len(pairs),
            "accuracy": accuracy, "tau": (2 * right - len(pairs)) / len(pairs)}
