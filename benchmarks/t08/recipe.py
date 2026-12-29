"""Multiscale discrimination of tertiary lymphoid structures (TLS)."""

import numpy as np
from scipy.spatial import cKDTree
from sklearn.metrics import average_precision_score, roc_auc_score

from ..t05.images import crops

MODULES = ["B", "T", "Follicular", "Organization", "High endothelial venules",
           "Plasma", "Myeloid", "Cycling"]
SIZES = (1, 7, 19)


def neighborhood_features(xy, modules, centers):
    """Compute scale-specific z-scores using all tissue spots in one section."""
    xy, modules, centers = map(np.asarray, (xy, modules, centers))
    if (xy.ndim != 2 or xy.shape[1] != 2 or len(xy) < max(SIZES)
            or modules.shape != (len(xy), len(MODULES))
            or any(a.dtype.kind not in "iuf" or not np.isfinite(a).all() for a in (xy, modules))
            or np.unique(xy, axis=0).shape[0] != len(xy)
            or centers.ndim != 1 or not centers.size or centers.dtype.kind not in "iu"
            or centers.min() < 0 or centers.max() >= len(xy)):
        raise ValueError("Need >=19 distinct XY spots, eight module means and valid center indices")
    nearest = cKDTree(xy).query(xy, k=max(SIZES))[1]
    scales = []
    for size in SIZES:
        means = modules[nearest[:, :size]].mean(axis=1)
        z = (means - means.mean(axis=0)) / np.maximum(means.std(axis=0), 1e-12)
        scales.append(z[centers])
    return np.stack(scales, axis=1).tolist()


def prepare(data: dict) -> dict:
    x = np.asarray(data.get("features"))
    if (x.ndim != 3 or not x.size or x.shape[1:] != (len(SIZES), len(MODULES))
            or x.dtype.kind not in "iuf" or not np.isfinite(x).all()):
        raise ValueError("Supply finite center x scale x module features")
    inputs = {"modules": MODULES.copy(), "sizes": list(SIZES), "features": x.tolist()}
    if "rgb" in data:
        inputs["rgb"] = crops(data["rgb"])
        if len(inputs["rgb"]) != len(x):
            raise ValueError("Supply one H&E crop per center")
    return {
        "prompt": "Rank immune-rich breast tissue centers by evidence for an organized "
                  "tertiary lymphoid structure versus an ordinary lymphoid aggregate. "
                  "Each center has section-standardized module means by neighborhood "
                  "size (including itself). Optional H&E RGB crops follow center order. "
                  "Return scores in input order from 0 (unlikely) to 100 (likely).",
        "inputs": inputs,
    }


def baseline(data: dict) -> dict:
    """Seven-spot B-cell score, monotonically rescaled to the answer range."""
    b = np.array(prepare(data)["inputs"]["features"])[:, 1, 0].astype(float)
    return {"scores": (50 + 100 * np.arctan(b) / np.pi).tolist()}


def score(reference: dict, prediction: dict) -> dict:
    y = np.asarray(reference.get("tls"))
    s = np.asarray(prediction.get("scores"))
    if (y.ndim != 1 or y.dtype.kind not in "iuf" or set(y.tolist()) != {0, 1}
            or s.shape != y.shape or s.dtype.kind not in "iuf" or not np.isfinite(s).all()
            or s.min() < 0 or s.max() > 100):
        raise ValueError("Require both binary labels and one finite score in [0,100] per center")
    return {"auroc": float(roc_auc_score(y, s)), "ap": float(average_precision_score(y, s))}
