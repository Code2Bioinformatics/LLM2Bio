"""Known-position interpolation of atlas masks or MERFISH counts."""

import numpy as np
from scipy.ndimage import distance_transform_edt
from scipy.special import kl_div


def _positions(values):
    z = np.asarray(values, dtype=float)
    if (z.ndim != 1 or not z.size or not np.isfinite(z).all()
            or np.any(np.abs(z) > 1e9) or np.any(np.diff(z) <= 0)):
        raise ValueError("Expected increasing finite positions in mm")
    return z


def _maps(obj):
    raw = obj.get("maps")
    if not isinstance(raw, dict) or not (set(raw) == {"counts"} or "Brain" in raw):
        raise ValueError("Supply counts alone or masks including Brain")
    maps = {k: np.asarray(v, dtype=float) for k, v in raw.items()}
    shape = next(iter(maps.values())).shape
    if len(shape) != 3 or min(shape) < 1 or any(m.shape != shape for m in maps.values()):
        raise ValueError("Expected matching stacks [section, row, column]")
    if "counts" in maps:
        m = maps["counts"]
        if (len(maps) != 1 or not np.isfinite(m).all() or m.min() < 0
                or m.max() > 1e12 or np.any(m.sum((1, 2)) < 1e-9)):
            raise ValueError("Expected nonnegative counts and positive plane totals")
    else:
        for m in maps.values():
            if not np.isin(m, [0, 1]).all() or np.any(m > maps["Brain"]):
                raise ValueError("Expected binary masks contained in Brain")
    return maps


def _parse(data):
    z = _positions(data.get("anchor_mm"))
    targets = _positions(data.get("target_mm"))
    maps = _maps(data)
    if (len(z) != len(next(iter(maps.values()))) or targets[0] <= z[0]
            or targets[-1] >= z[-1] or np.intersect1d(z, targets).size):
        raise ValueError("Each hidden position must lie strictly between observed planes")
    return z, targets, maps


def prepare(data: dict) -> dict:
    z, targets, maps = _parse(data)
    task = ("Estimate retained MERFISH cell counts per bin, nonnegative with positive totals."
            if "counts" in maps else
            "Estimate binary atlas masks. Keep each subregion inside the Brain mask.")
    return {
        "prompt": "Reconstruct aligned mouse coronal sections at target_mm from anchor_mm. "
                  + task + " Return maps keyed as given with stacks [target, row, column] "
                  "in target order on the same grid.",
        "inputs": {"anchor_mm": z.tolist(), "target_mm": targets.tolist(),
                   "maps": {k: v.tolist() for k, v in maps.items()}},
    }


def _distance(mask):
    if not mask.any():
        return np.full(mask.shape, -6.0)
    return distance_transform_edt(mask) - distance_transform_edt(~mask)


def baseline(data: dict) -> dict:
    """Blend adjacent counts or signed distance fields at the actual depth."""
    z, targets, maps = _parse(data)
    right = np.searchsorted(z, targets)
    left = right - 1
    w = ((targets - z[left]) / (z[right] - z[left]))[:, None, None]
    result = {}
    for name, stack in maps.items():
        if name != "counts":
            stack = np.stack([_distance(m.astype(bool)) for m in stack])
        values = (1 - w) * stack[left] + w * stack[right]
        # Decimal millimeter positions can round a zero-distance boundary
        # slightly below zero. Include boundary ties as on the integer grid.
        result[name] = values if name == "counts" else (values >= -1e-12).astype(int)
    if "Brain" in result:
        for mask in result.values():
            mask &= result["Brain"]
    return {"maps": {k: v.tolist() for k, v in result.items()}}


def _js_distance(x, y):
    p, q = x / x.sum(), y / y.sum()
    mid = (p + q) / 2
    divergence = (kl_div(p, mid) + kl_div(q, mid)).sum() / (2 * np.log(2))
    return float(np.sqrt(max(0.0, divergence)))


def score(reference: dict, prediction: dict) -> dict:
    truth, pred = _maps(reference), _maps(prediction)
    if truth.keys() != pred.keys() or any(truth[k].shape != pred[k].shape for k in truth):
        raise ValueError("Match every reference channel and plane")
    if "counts" in truth:
        a, b = truth["counts"], pred["counts"]
        distances = [_js_distance(x, y) for x, y in zip(a, b)]
        if not np.isfinite(distances).all():
            raise ValueError("Counts exceed numerical precision")
        totals = a.sum((1, 2))
        return {"mean_js_distance": float(np.mean(distances)), "per_plane": distances,
                "count_mae": float(np.abs(a - b).mean()),
                "relative_total_error": float(np.mean(abs(b.sum((1, 2)) / totals - 1)))}

    dice = {}
    for name, mask in truth.items():
        total = mask.sum() + pred[name].sum()
        dice[name] = float(2 * (mask * pred[name]).sum() / total) if total else None
    internal = [v for k, v in dice.items() if k != "Brain" and v is not None]
    return {"dice": dice, "macro_internal": float(np.mean(internal)) if internal else None}

