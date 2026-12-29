"""Anonymous RNA coordinates relative to cell and nuclear outlines."""

import numpy as np
from sklearn.metrics import average_precision_score, f1_score, roc_auc_score

LABELS = ["cell_edge", "cytoplasmic", "none", "nuclear", "nuclear_edge"]


def _coordinates(case, key, minimum):
    xy = np.asarray(case.get(key), float)
    if xy.ndim != 2 or xy.shape[1] != 2 or len(xy) < minimum or not np.isfinite(xy).all():
        raise ValueError(f"Invalid coordinates for {key}")
    return xy


def _area(poly):
    x, y = poly.T
    area = abs(x @ np.roll(y, 1) - y @ np.roll(x, 1)) / 2
    if area <= 0:
        raise ValueError("Degenerate polygon")
    return area


def prepare(data: dict) -> dict:
    cases = []
    for case in data.get("cases", []):
        cell = _coordinates(case, "cell", 3)
        nucleus = _coordinates(case, "nucleus", 3)
        points = _coordinates(case, "points", 1)
        if _area(nucleus) >= _area(cell):
            raise ValueError("Expected smaller nuclear area")
        cases.append({"cell": cell.tolist(), "nucleus": nucleus.tolist(),
                      "points": points.tolist()})
    if not cases:
        raise ValueError("Supply at least one case")
    return {
        "prompt": "Each case gives cell and nucleus polygons and RNA molecule points "
                  "in the same xy frame. Return scores as one row of five independent "
                  "0-100 confidences per case, in order: cell edge clustering, diffuse "
                  "cytoplasmic localization, no preference, nuclear enrichment, "
                  "clustering along either side of the nuclear boundary.",
        "inputs": cases,
    }


def _geometry(points, poly):
    """Ray crossing and nearest segment distance in equivalent radii."""
    inside = np.zeros(len(points), dtype=bool)
    distance = np.full(len(points), np.inf)
    x, y = points.T
    for a, b in zip(poly, np.roll(poly, -1, axis=0)):
        edge = b - a
        if not edge.any():
            continue
        if edge[1]:
            crosses = (a[1] > y) != (b[1] > y)
            inside ^= crosses & (x < a[0] + edge[0] * (y - a[1]) / edge[1])
        u = np.clip((points - a) @ edge / (edge @ edge), 0, 1)
        gap = np.linalg.norm(points - a - u[:, None] * edge, axis=1)
        distance = np.minimum(distance, gap)
    return inside, distance / np.sqrt(_area(poly) / np.pi)


def baseline(data: dict) -> dict:
    """Untrained geometry rule. Scores are heuristic, not calibrated."""
    rows = []
    for case in prepare(data)["inputs"]:
        cell, nuc, points = (np.asarray(case[key]) for key in ("cell", "nucleus", "points"))
        _, dc = _geometry(points, cell)
        inside, dn = _geometry(points, nuc)
        expected = _area(nuc) / _area(cell)
        delta = inside.mean() - expected
        nuclear = max(0, delta) / (1 - expected)
        cytoplasm = max(0, -delta) / expected
        outer = (dc < 0.15).mean()
        inner = (dn < 0.15).mean()
        none = 1 - max(outer, inner, nuclear, cytoplasm)
        rows.append((100 * np.clip([outer, cytoplasm, none, nuclear, inner], 0, 1)).tolist())
    return {"scores": rows}


def score(reference: dict, prediction: dict) -> dict:
    y = np.asarray(reference.get("labels"), float)
    p = np.asarray(prediction.get("scores"), float)
    if (y.ndim != 2 or not len(y) or y.shape[1] != 5 or p.shape != y.shape
            or not np.isin(y, [0, 1]).all() or not ((0 <= p) & (p <= 100)).all()):
        raise ValueError("Expected binary labels and aligned five-column scores in [0,100]")
    called = p >= 50
    f1 = f1_score(y, called, average=None, zero_division=0)
    valid = np.ptp(y, axis=0) > 0

    def macro(metric):
        if not valid.any():
            return None
        return float(np.mean([metric(y[:, i], p[:, i]) for i in np.flatnonzero(valid)]))

    return {
        "macro_f1": float(f1.mean()),
        "f1_by_label": dict(zip(LABELS, f1.tolist())),
        "micro_f1": float(f1_score(y, called, average="micro", zero_division=0)),
        "exact_match": float((y == called).all(axis=1).mean()),
        "ranking_labels": int(valid.sum()),
        "macro_ap": macro(average_precision_score),
        "macro_auroc": macro(roc_auc_score),
    }
