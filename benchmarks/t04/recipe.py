"""Named cortical polygons on a square Visium coordinate frame."""

import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.preprocessing import StandardScaler

from .spatial import layers, points, scale, smooth

CHANNELS = "PC1 PC2 PC3 MBP CUX2 PCP4 RELN RORB TLE4".split()


def prepare(data: dict) -> dict:
    xy = points(data["xy"])
    panel = scale(smooth(xy, data["features"], len(CHANNELS)))
    return {
        "prompt": "Partition this cortical section into the listed layers (superficial "
                  "to deep, WM is white matter). x increases right, y down. Return a "
                  "JSON object mapping each layer to one polygon of at least three "
                  "ordered [x,y] vertices in [0,1000]^2. Cover tissue without overlap. "
                  "Panel rows match xy and contain smoothed, scaled channels.",
        "inputs": {"layers": layers(data["layers"]), "xy": xy.tolist(),
                   "channels": CHANNELS, "panel": panel.round(5).tolist()},
    }


def baseline(data: dict) -> dict:
    """Equal-depth horizontal bands, with the MBP-rich end assigned deep."""
    panel = prepare(data)["inputs"]
    names = panel["layers"]
    y = np.asarray(panel["xy"])[:, 1]
    if np.dot(y - y.mean(), np.asarray(panel["panel"])[:, 3]) < 0:
        names = names[::-1]
    edges = np.linspace(y.min(), y.max(), len(names) + 1).tolist()
    edges[0], edges[-1] = 0, 1000
    if len(set(edges)) != len(edges):
        edges = np.linspace(0, 1000, len(names) + 1).tolist()
    return {name: [[0, a], [1000, a], [1000, b], [0, b]]
            for name, a, b in zip(names, edges, edges[1:])}


def panel_control(data: dict, reference: dict) -> dict:
    """Fit on all spots, then evaluate only those with annotations."""
    panel = prepare(data)["inputs"]
    x = StandardScaler().fit_transform(panel["panel"])
    clusters = KMeans(n_clusters=len(panel["layers"]), n_init=20, random_state=42).fit_predict(x)
    labels = reference["labels"]
    mask = np.array([bool(label) for label in labels])
    if not mask.any() or len(mask) != len(clusters):
        raise ValueError("Expected aligned spot labels and at least one annotation")
    return {"ari": float(adjusted_rand_score(np.array(labels, str)[mask], clusters[mask]))}


def _inside(xy, vertices):
    if (not isinstance(vertices, list)
            or any(not isinstance(pt, list) or len(pt) != 2 or
                   any(type(v) not in (int, float) for v in pt) for pt in vertices)):
        raise ValueError("Expected numeric vertex pairs")
    poly = np.asarray(vertices, float)
    if (len(set(map(tuple, poly))) < 3 or not np.isfinite(poly).all()
            or poly.min() < 0 or poly.max() > 1000):
        raise ValueError("Need at least three distinct vertices in bounds")
    x, y = xy.T
    odd = np.zeros(len(x), bool)
    boundary = odd.copy()
    for (a, b), (c, d) in zip(poly, np.roll(poly, 1, axis=0)):
        cross = (c-a)*(y-b) - (d-b)*(x-a)
        boundary |= ((np.abs(cross) < 1e-8) & ((x-a)*(x-c) <= 0) & ((y-b)*(y-d) <= 0))
        if b != d:
            odd ^= ((b > y) != (d > y)) & (cross / (d-b) > 0)
    return odd | boundary


def score(reference: dict, prediction: dict) -> dict:
    names = layers(reference["layers"])
    if not isinstance(prediction, dict) or set(prediction) != set(names):
        raise ValueError("One polygon required per layer")
    xy = points(reference["xy"])
    labels = reference["labels"]
    if len(labels) != len(xy) or any(v and v not in names for v in labels):
        raise ValueError("Invalid spot labels")
    mask = np.array([bool(v) for v in labels])
    if not mask.any():
        raise ValueError("No annotated spots")
    hits = np.column_stack([_inside(xy[mask], prediction[k]) for k in names])
    count = hits.sum(axis=1)
    pred = np.where(count, np.array(names)[hits.argmax(axis=1)], "uncovered")
    truth = np.array(labels, dtype=str)[mask]
    return {"ari": float(adjusted_rand_score(truth, pred)),
            "named_accuracy": float(np.mean(truth == pred)),
            "coverage": float(np.mean(count > 0)), "overlap": int(sum(count > 1)),
            "uncovered": int(sum(count == 0))}
