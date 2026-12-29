"""Recover four purified immune source fractions from pooled marker UMIs."""

import numpy as np
from scipy.optimize import nnls

SOURCES = ("B", "M", "T", "N")


def _matrix(value, width):
    a = np.asarray(value, dtype=float)
    if (a.ndim != 2 or not a.size or a.shape[1] != width
            or not np.isfinite(a).all() or a.min() < 0):
        raise ValueError(f"Expected a nonnegative finite matrix of width {width}")
    return a


def prepare(data: dict) -> dict:
    panels = data.get("markers", {})
    if set(panels) != set(SOURCES) or any(
        not isinstance(group, list) or not group for group in panels.values()
    ):
        raise ValueError("Supply four nonempty marker lists")
    genes = [g for code in SOURCES for g in panels[code]]
    if any(not isinstance(g, str) or not g.strip() for g in genes) or len(set(genes)) != len(genes):
        raise ValueError("Supply distinct gene symbols")
    counts = _matrix(data.get("counts"), len(genes))
    size = np.asarray(data.get("cells"))
    if (size.shape != (len(counts),) or size.dtype.kind not in "iu"
            or size.min() < 1 or (counts != np.floor(counts)).any()):
        raise ValueError("Expected integer UMIs and a positive cell count per pool")
    inputs = {"genes": genes, "markers": {k: panels[k] for k in SOURCES},
              "counts": counts.tolist(), "cells": size.tolist()}
    if "means" in data:
        means = _matrix(data["means"], len(genes))
        if len(means) != 4:
            raise ValueError("Supply one reference mean per source")
        inputs["means"] = means.round(3).tolist()
    return {
        "prompt": "Estimate cell fractions from pooled raw UMIs in genes order. "
                  "Sources in order are B cells, monocytes, helper T cells and NK cells "
                  "(B, M, T, N). If available, means gives per-cell reference UMIs in "
                  "source order. Return fractions as one row of four nonnegative weights "
                  "per pool in the same source order. Estimate proportions of cells.",
        "inputs": inputs,
    }


def _normalize(a):
    scale = a.max(1, keepdims=True)
    scaled = a / np.where(scale > 1e200, scale, 1.0)
    total = scaled.sum(1, keepdims=True)
    return np.divide(scaled, total, out=np.full_like(scaled, 0.25), where=total > 0)


def baseline(data: dict) -> dict:
    inputs = prepare(data)["inputs"]
    x = np.asarray(inputs["counts"])
    if "means" in inputs:
        design = np.asarray(inputs["means"]).T
        weights = np.stack([nnls(design, row)[0] for row in x])
    else:
        widths = [len(inputs["markers"][k]) for k in SOURCES]
        blocks = np.split(x, np.cumsum(widths)[:-1], axis=1)
        weights = np.column_stack([block.mean(1) for block in blocks])
    return {"fractions": _normalize(weights).tolist()}


def score(reference: dict, prediction: dict) -> dict:
    y, x = (_matrix(obj.get("fractions"), 4) for obj in (reference, prediction))
    if x.shape != y.shape or (y.max(1) == 0).any():
        raise ValueError("Require matching rows and positive reference totals")
    y, x = _normalize(y), _normalize(x)
    error = abs(y - x)
    chosen = x == x.max(1, keepdims=True)
    correct = y == y.max(1, keepdims=True)
    hits = (chosen & correct).sum(1) / chosen.sum(1)
    correlations = {}
    for code, a, b in zip(SOURCES, y.T, x.T):
        # Leave undefined correlations out of the numeric results.
        if np.ptp(a) > 0 and np.ptp(b) > 0:
            correlations[code] = float(np.corrcoef(a / np.ptp(a), b / np.ptp(b))[0, 1])
    return {"rmse": float(np.sqrt(np.mean(error ** 2))), "mae": float(error.mean()),
            "mean_tv": float(error.sum(1).mean() / 2), "dominant": float(hits.mean()),
            "prediction_ties": int((chosen.sum(1) > 1).sum()), "pearson": correlations}

