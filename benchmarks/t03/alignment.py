"""Shared anonymous spot input and marker-density registration control."""

import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.optimize import minimize


def sections(data, letters, normalize=False):
    """Keep only coordinates and intensities, independently sort each section."""
    out = {}
    for key in letters:
        rows = np.array(data.get(key), dtype=float)
        if rows.ndim != 2 or rows.shape[1] != 6 or len(rows) < 2:
            raise ValueError("Expected two or more [x,y,g1,g2,g3,g4] rows per section")
        xy, markers = rows[:, :2], rows[:, 2:]
        if not np.isfinite(rows).all() or np.any((markers < 0) | (markers > 1)):
            raise ValueError("Expected finite coordinates and marker intensities in [0,1]")
        span = np.ptp(xy, axis=0)
        if span.max() == 0 or not np.isfinite(span).all():
            raise ValueError("Each section must span distinct locations")
        if normalize:
            xy[:] = 500 + 940 * ((xy - xy.min(axis=0) - span / 2) / span.max())
        if np.max(np.abs(xy - 500)) > 950:
            raise ValueError("Coordinates outside the registration canvas")
        out[key] = rows[np.lexsort((xy[:, 1], xy[:, 0]))].tolist()
    return out


def rotation(angle):
    """Clockwise for row vectors in image coordinates."""
    theta = np.deg2rad(angle % 360)
    c, s = np.cos(theta), np.sin(theta)
    return np.array([[c, s], [-s, c]])


def _field(xy, signals):
    # Bilinear splatting into 20-unit pixels, then one-pixel smoothing.
    pixels = (xy + 500) / 20 - 0.5
    if pixels.min() < 0 or pixels.max() >= 99:
        return None
    base = np.floor(pixels).astype(int)
    x, y = (pixels - base).T
    indices = base[:, 1] * 100 + base[:, 0]
    cells = (indices[:, None] + [0, 1, 100, 101]).ravel()
    fractions = np.column_stack(((1-x)*(1-y), x*(1-y), (1-x)*y, x*y))
    maps = np.stack([
        np.bincount(cells, (w[:, None] * fractions).ravel(), minlength=10000)
        for w in signals.T
    ])
    smooth = gaussian_filter(maps.reshape(5, 100, 100), (0, 1, 1), mode="constant")
    flat = smooth.reshape(5, -1)
    return flat / np.maximum(np.linalg.norm(flat, axis=1, keepdims=True), 1e-15)


def fit(fixed, moving):
    """Return the B-to-A similarity transform and weighted cosine cost."""
    a, b = np.asarray(fixed), np.asarray(moving)
    x, y = a[:, :2], b[:, :2]
    cx, cy = x.mean(axis=0), y.mean(axis=0)
    target = _field(x, np.column_stack((np.ones(len(x)), a[:, 2:])))
    signals = np.column_stack((np.ones(len(y)), b[:, 2:]))
    # Use RMS radii so that spot count alone cannot change the scale seed.
    radius_x = np.sqrt(np.mean(np.sum((x - cx) ** 2, axis=1)))
    radius_y = np.sqrt(np.mean(np.sum((y - cy) ** 2, axis=1)))
    ratio = np.clip(radius_x / radius_y, 0.7, 1.4)

    def cost(z):
        angle, scale, tx, ty = z
        moved = (y - cy) @ rotation(angle) * scale + cx + [tx, ty]
        field = _field(moved, signals)
        if field is None:
            return 2.0
        similarity = (target * field).sum(axis=1)
        return float(1 - 0.5 * (similarity[0] + similarity[1:].mean()))

    starts = ([angle, scale, 0, 0] for angle in range(-180, 180, 10)
              for scale in sorted({1.0, float(ratio)}))
    start = min(starts, key=cost)
    bounds = [(start[0]-15, start[0]+15), (0.7, 1.4), (-100, 100), (-100, 100)]
    result = minimize(cost, start, method="L-BFGS-B", bounds=bounds,
                      options={"maxiter": 60, "eps": [1e-4, 1e-6, 5e-4, 5e-4]})
    best = min([start, result.x], key=cost)
    angle, scale, tx, ty = best
    shift = cx - 500 - (cy - 500) @ rotation(angle) * scale + [tx, ty]
    return dict(angle=float(angle), scale=float(scale), dx=float(shift[0]),
                dy=float(shift[1])), cost(best)
