"""Spatial panel utilities shared by the cortical section recipes."""

import numpy as np
from scipy.spatial import cKDTree


def points(rows, minimum=2):
    xy = np.asarray(rows, dtype=float)
    if (xy.ndim != 2 or xy.shape[1] != 2 or len(xy) < minimum
            or not np.isfinite(xy).all() or xy.min() < 0 or xy.max() > 1000
            or len(np.unique(xy, axis=0)) != len(xy)):
        raise ValueError("Expected distinct spot coordinates in [0,1000]^2")
    return xy


def layers(names):
    if (not isinstance(names, list) or len(names) < 2
            or any(x not in ("L1", "L2", "L3", "L4", "L5", "L6", "WM") for x in names)
            or len(set(names)) != len(names)):
        raise ValueError("Expected distinct cortical layer names")
    return names


def smooth(xy, values, width):
    z = np.asarray(values, dtype=float)
    if z.shape != (len(xy), width) or not np.isfinite(z).all():
        raise ValueError(f"Expected {width} finite features per spot")
    tree = cKDTree(xy)
    sigma = 1.15 * np.median(tree.query(xy, k=2)[0][:, 1])
    weights = tree.sparse_distance_matrix(tree, 3 * sigma, output_type="coo_matrix")
    weights.data = np.exp(-0.5 * (weights.data / sigma) ** 2)
    return (weights @ z) / np.asarray(weights.sum(axis=1))


def scale(z):
    lo, hi = np.percentile(z, [1, 99], axis=0)
    return np.clip((z - lo) / np.maximum(hi - lo, 1e-6), 0, 1)
