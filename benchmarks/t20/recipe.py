"""Independent ordering of already oriented MERFISH coronal sections."""

import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial.distance import cdist


def _panels(data):
    panels = data.get("panels")
    if not isinstance(panels, dict) or len(panels) < 2:
        raise ValueError("At least two anonymous panels required")
    if any(not isinstance(k, str) or not k.strip() for k in panels):
        raise ValueError("Use nonempty string panel IDs")
    names = sorted(panels)
    a = np.asarray([panels[k] for k in names], dtype=float)
    if (a.ndim != 3 or min(a.shape) == 0 or not np.isfinite(a).all()
            or a.min() < 0 or a.max() > 1e12 or np.any(a.sum((1, 2)) <= 0)):
        raise ValueError("Expected same-size nonnegative density grids with positive mass")
    return names, a


def prepare(data: dict) -> dict:
    names, maps = _panels(data)
    return {
        "prompt": "Order these adult mouse coronal MERFISH sections from anterior to "
                  "posterior using tissue outlines, density patterns and anatomical "
                  "continuity. Each grid shows retained cell counts on the same scale. "
                  "Rows run dorsal to ventral, columns lateral to medial. Return an "
                  "object with key order listing each panel ID exactly once.",
        "inputs": {"panels": dict(zip(names, maps.tolist()))},
    }


def baseline(data: dict) -> dict:
    """Select the shortest greedy route over all starts, then orient by area."""
    names, maps = _panels(data)
    smooth = gaussian_filter(maps, sigma=(0, 1.2, 1.2))
    area = (gaussian_filter(maps, sigma=(0, 3, 3)) > 0.02).sum(axis=(1, 2))
    n = len(names)
    features = np.sqrt(smooth.reshape(n, -1))
    distances = cdist(features, features)
    neighbors = np.argsort(distances, axis=1, kind="stable")

    def route(start):
        path = [start]
        unused = set(range(n)) - {start}
        while unused:
            nxt = next(j for j in neighbors[path[-1]] if j in unused)
            path.append(nxt)
            unused.remove(nxt)
        return distances[path[:-1], path[1:]].sum(), path

    _, best = min(route(i) for i in range(n))
    def endpoint(i):
        return area[i], maps[i].sum()

    if endpoint(best[0]) > endpoint(best[-1]):
        best.reverse()
    return {"order": [names[j] for j in best]}


def _order(obj):
    ids = obj.get("order")
    if (not isinstance(ids, list) or len(ids) < 2
            or any(not isinstance(k, str) or not k.strip() for k in ids)
            or len(ids) != len(set(ids))):
        raise ValueError("Expected a list of at least two unique panel IDs")
    return ids


def score(reference: dict, prediction: dict) -> dict:
    expected, given = _order(reference), _order(prediction)
    if set(expected) != set(given):
        raise ValueError("Every reference panel must appear exactly once")
    rank = {key: i for i, key in enumerate(given)}
    r = np.array([rank[key] for key in expected])
    n = len(r)
    inversions = sum(int((r[i + 1:] < x).sum()) for i, x in enumerate(r))
    accuracy = 1 - 2 * inversions / (n * (n - 1))
    delta = np.diff(r)
    error = r - np.arange(n)
    out = {
        "tau": 2 * accuracy - 1, "pairs": accuracy, "inversions": inversions,
        "rho": float(1 - 6 * (error ** 2).sum() / (n * (n ** 2 - 1))),
        "rank_mae": float(abs(error).mean()), "max_rank_error": int(abs(error).max()),
        "adjacent": float((delta > 0).mean()), "exact_edge": float((delta == 1).mean()),
        "abs_edge": float((abs(delta) == 1).mean()), "exact_positions": int((error == 0).sum()),
    }
    if "positions_mm" in reference:
        z = np.asarray(reference["positions_mm"], dtype=float)
        if (z.shape != (n,) or not np.isfinite(z).all()
                or np.any(abs(z) > 1e9) or np.any(np.diff(z) <= 0)):
            raise ValueError("Supply increasing finite axial slots in reference order")
        out["position_mae_mm"] = float(abs(z[r] - z).mean())
    return out

