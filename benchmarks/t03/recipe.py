"""One anonymous fixed and moving section per question."""

from math import hypot, isfinite

import numpy as np
from scipy.spatial import cKDTree

from .alignment import fit, rotation, sections


def prepare(data: dict) -> dict:
    return {
        "prompt": (
            "Align moving B to fixed A. Rows give x right, y down and four matched "
            "marker intensities in [0,1]. Return angle (clockwise degrees) and "
            "positive isotropic scale about (500,500), then translations dx and dy."
        ),
        "inputs": sections(data, "AB"),
    }


def baseline(data: dict) -> dict:
    inputs = sections(data, "AB")
    return fit(inputs["A"], inputs["B"])[0]


def _parameters(obj):
    keys = ("angle", "scale", "dx", "dy")
    if not isinstance(obj, dict) or set(obj) != set(keys):
        raise ValueError("Expect angle, scale, dx and dy")
    values = [obj[k] for k in keys]
    if any(type(v) not in (int, float) or not isfinite(v) for v in values) or values[1] <= 0:
        raise ValueError("Transform must be finite with positive scale")
    return values


def _points(rows):
    points = np.asarray(rows, dtype=float)
    if points.ndim != 2 or points.shape[1] != 2 or not len(points) or not np.isfinite(points).all():
        raise ValueError("Expected nonempty finite XY coordinates")
    return points


def _labeled(reference, key):
    points = _points(reference.get(key))
    labels = reference.get(key + "_layers")
    if not isinstance(labels, list) or len(labels) != len(points):
        raise ValueError("Provide one layer per coordinate")
    valid = np.array([v is not None and v != "" for v in labels])
    if not valid.any():
        raise ValueError("No labeled spots")
    return points[valid], np.asarray(labels, dtype=object)[valid]


def _real(reference, transform):
    fixed, a = _labeled(reference, "A")
    moving, b = _labeled(reference, "B")
    if len(fixed) < 2:
        raise ValueError("At least two labeled fixed spots required")
    tree = cKDTree(fixed)
    spacing = np.median(tree.query(fixed, k=2)[0][:, 1])

    def matches(points):
        distances, indices = tree.query(points, k=2)
        if not np.isfinite(distances).all():
            raise ValueError("Distances out of range")
        # Equal distances select the earliest labeled reference row.
        for i in np.flatnonzero(np.isclose(*distances.T, rtol=1e-12, atol=1e-11)):
            indices[i, 0] = np.sum((fixed - points[i])**2, axis=1).argmin()
        return a[indices[:, 0]] == b, distances[:, 0]

    before, _ = matches(moving)
    same, distances = matches(transform(moving))
    near = distances <= 2 * spacing
    return dict(n=len(same), agreement=float(same.mean()), identity=float(before.mean()),
                gain=float(same.mean() - before.mean()), median_distance=float(np.median(distances)),
                within_two=float(near.mean()), within_two_and_same=float((near & same).mean()))


def score(reference: dict, prediction: dict) -> dict:
    angle, scale, dx, dy = _parameters(prediction)

    def transform(xy):
        return (xy - 500) @ rotation(angle) * scale + 500 + [dx, dy]

    if "forward" not in reference:
        return _real(reference, transform)

    fixed = _points(reference.get("A"))
    theta, factor, x, y = _parameters(reference["forward"])
    moving = (fixed - 500) @ rotation(theta) * factor + 500 + [x, y]
    inverse_shift = -np.array([x, y], dtype=float) @ rotation(-theta) / factor

    def rmse(points):
        return float(np.sqrt(np.mean(np.sum((points - fixed)**2, axis=1))))

    metrics = dict(rmse=rmse(transform(moving)), rmse_before=rmse(moving),
                   angle_error=abs((angle + theta + 180) % 360 - 180),
                   scale_error=abs(scale - 1 / factor),
                   shift_error=hypot(*([dx, dy] - inverse_shift)))
    if not all(map(isfinite, metrics.values())):
        raise ValueError("Transform out of range")
    return metrics
