"""One spatial signal per question. All arrays are in row-major order."""

from itertools import permutations

import numpy as np
from scipy.special import kl_div
from scipy.stats import rankdata


def _grid(values, shape=None):
    a = np.asarray(values)
    if (a.ndim != 2 or not a.size or a.shape[1] % 2 or a.dtype.kind not in "iuf"
            or (shape is not None and a.shape != shape)):
        raise ValueError("Expected a matching numeric grid of even width")
    a = a.astype(float)
    if not np.isfinite(a.sum()) or a.min() < 0 or a.sum() <= 0:
        raise ValueError("Each grid needs finite nonnegative values with positive total")
    return a


def _prob(a):
    return a / a.sum()


def _days(keys):
    days = list(keys)
    if (not days or len(set(days)) != len(days)
            or any(not isinstance(k, str) or not k.isascii() or not k.isdecimal()
                   or str(int(k)) != k for k in days)):
        raise ValueError("Use distinct nonnegative integer days as decimal strings")
    return sorted(days, key=int)


def _mode(data):
    mode = data.get("mode")
    if mode not in ("mass", "E", "H"):
        raise ValueError("Unknown task mode")
    return mode


def _counts(values, shape):
    cells = _grid(values, shape)
    if not np.equal(cells, np.floor(cells)).all():
        raise ValueError("Cell counts must be integral")
    return cells


def _rate(frame, mass, shrink):
    cells = _counts(frame.get("cells"), mass.shape)
    if np.any(mass[cells == 0]):
        raise ValueError("Signal outside occupied bins")
    numerator = _prob(mass) * cells.sum() + shrink
    rate = 100 * numerator / np.maximum(1, cells + shrink)
    return cells, rate


def _quantize(a):
    exact = _prob(a).ravel() * 10000
    counts = exact.astype(int)
    order = np.argsort(counts - exact, kind="stable")
    counts[order[:10000 - counts.sum()]] += 1
    return counts.reshape(a.shape).tolist()


def prepare(data: dict) -> dict:
    """Expose only the chosen channel, visible frames and allowed morphology."""
    mode = _mode(data)
    days = _days(data["anchors"])
    targets = _days(data["targets"])
    if len(days) < 2 or set(days).intersection(targets) or int(targets[0]) < int(days[0]):
        raise ValueError("Need two or more anchors and separate later targets")
    if data["channel"] not in ("cells", "ATF3/TNC/S100A10", "SOX2/NES/SLC1A3", "DCX/GAP43/NPTX1"):
        raise ValueError("Unknown signal")
    if mode != "mass" and data["channel"] == "cells":
        raise ValueError("Rate prediction requires a marker channel")
    inputs = {"channel": data["channel"], "anchors": {}, "targets": targets}
    shape = None
    for day in days:
        frame = data["anchors"][day]
        mass = _grid(frame.get("mass"), shape)
        shape = mass.shape
        if mode == "mass":
            visible = {"mass": _quantize(mass)}
        else:
            cells, rate = _rate(frame, mass, 10)
            visible = {"cells": cells.tolist(), "rate": np.rint(rate).tolist()}
        inputs["anchors"][day] = visible
    prompt = (
        "Predict missing days after injury in independent axolotl brain sections. "
        "Dorsal is up and injury is on the right. Grids use relative coordinates. "
        "The signal is cell count or summed per-cell mean log1p marker counts. "
        "Return a JSON object mapping each target day string to a nonnegative "
        "grid of the same shape, with positive total, in the same orientation. "
    )
    if mode == "mass":
        prompt += "Predict spatial signal mass in units of 1/10000 of the section total."
    else:
        prompt += (
            "Predict per-cell signal rates, where 100 is the daily section mean. "
            "Visible rates use ten pseudo-cells at that mean. Use 100 for empty bins. "
        )
    if mode == "H":
        inputs["target_cells"] = {
            d: _counts(data["target_cells"][d], shape).tolist() for d in targets
        }
        prompt += "Target cell counts are provided as known morphology."
    return {"prompt": prompt, "inputs": inputs}


def baseline(data: dict, method="linear") -> dict:
    """Interpolate by elapsed days or extrapolate from the final two anchors."""
    inputs = prepare(data)["inputs"]
    field = "mass" if data["mode"] == "mass" else "rate"
    anchors = {int(k): np.array(v[field], float) for k, v in inputs["anchors"].items()}
    days = sorted(anchors)
    result = {}
    for day in inputs["targets"]:
        t = int(day)
        if method == "nearest":
            value = anchors[min(days, key=lambda d: abs(t - d))]
        elif method == "mean":
            value = np.mean(list(anchors.values()), axis=0)
        elif method == "constant" and field == "rate":
            value = np.full_like(anchors[days[0]], 100)
        elif method == "linear":
            i = min(np.searchsorted(days, t), len(days) - 1)
            left, right = days[i - 1:i + 1]
            w = (t - left) / (right - left)
            value = np.maximum((1 - w) * anchors[left] + w * anchors[right], 0)
        else:
            raise ValueError("Unsupported baseline for this mode")
        result[day] = (10000 * _prob(value) if field == "mass" else value).tolist()
    return result


def _hot(a, k):
    cutoff = np.sort(a)[-k]
    above, tied = a > cutoff, a == cutoff
    return above + tied * ((k - above.sum()) / tied.sum())


def _corr(a, b):
    if np.ptp(a) == 0 or np.ptp(b) == 0:
        return None
    return float(np.corrcoef(a, b)[0, 1])


def _measures(pred, truth):
    rows, cols = truth.shape
    y, x = np.indices(truth.shape)
    a, b = _prob(pred).ravel(), _prob(truth).ravel()
    delta = a - b
    k = int(np.ceil(a.size / 10))
    midpoint = (a + b) / 2
    divergence = (kl_div(a, midpoint) + kl_div(b, midpoint)).sum()
    js = np.sqrt(max(0.0, divergence / (2 * np.log(2))))
    return {
        "js_distance": float(js),
        "total_variation": float(abs(delta).sum() / 2),
        "pearson": _corr(a, b),
        "spearman": _corr(rankdata(a), rankdata(b)),
        "hotspot_overlap": float(_hot(a, k) @ _hot(b, k) / k),
        "centroid_error": float(np.hypot(delta @ x.ravel() / cols, delta @ y.ravel() / rows)),
        "injured_mass_error": float(abs(delta[x.ravel() >= cols // 2].sum())),
    }


def _timing(rates, truth, counts):
    mask = np.min(counts, axis=0) >= 20
    out = {"common_bins": int(mask.sum()), "clock_rank": None, "change_cosine": None}
    if not mask.any():
        return out
    a, b = np.stack(rates)[:, mask], np.stack(truth)[:, mask]
    cost = np.sqrt(np.mean((a[:, None] - b[None, :]) ** 2, axis=2))
    out["rate_rmse"] = float(cost.diagonal().mean())
    if len(a) == 3:
        costs = [cost[range(3), p].mean() for p in permutations(range(3))]
        out["clock_rank"] = int(1 + np.sum(np.array(costs) < costs[0] - 1e-10))
        out["best_ties"] = int(np.sum(np.abs(np.array(costs) - min(costs)) < 1e-10))
    u, v = np.diff(a, axis=0), np.diff(b, axis=0)
    norm = np.linalg.norm(u) * np.linalg.norm(v)
    if norm > 1e-10:
        out["change_cosine"] = float(np.sum(u * v) / norm)
    return out


def score(reference: dict, prediction: dict) -> dict:
    """Score against hidden mass, using observed target counts in both rate modes."""
    mode = _mode(reference)
    days = _days(reference["frames"])
    if not isinstance(prediction, dict) or set(prediction) != set(days):
        raise ValueError("Expected exactly the requested days")
    scores, rates, truth, counts = {}, [], [], []
    shape = None
    for d in days:
        frame = reference["frames"][d]
        mass = _grid(frame.get("mass"), shape)
        shape = mass.shape
        pred = _grid(prediction[d], shape)
        if pred.max() > 100000:
            raise ValueError("Predictions must not exceed 100000 per bin")
        if mode != "mass":
            n, rate = _rate(frame, mass, 0)
            rates.append(pred)
            truth.append(rate)
            counts.append(n)
            pred = _grid(n * pred)
        scores[d] = _measures(pred, mass)
    means = {}
    for metric in scores[days[0]]:
        values = [row[metric] for row in scores.values() if row[metric] is not None]
        means[metric] = float(np.mean(values)) if values else None
    result = {"mean": means, "by_day": scores}
    if rates:
        result["timing"] = _timing(rates, truth, counts)
    return result

