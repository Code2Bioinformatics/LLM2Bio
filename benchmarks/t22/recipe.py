"""Predict measured detection using a disjoint marker panel."""
import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score

from ..t21.osm import GUIDE, TARGET, array, marker


def prepare(data: dict) -> dict:
    n = len(data.get("area", []))
    area = array(data.get("area"), (n,))
    guide = array(data.get("guide"), (n, 8))
    if area.min() <= 0 or np.any(guide % 1):
        raise ValueError("Expected positive areas and integer marker counts")
    inputs = dict(area=area.tolist(), guide=guide.tolist(), markers=GUIDE, targets=TARGET)
    if "table" in data:
        table = data["table"]
        cut = array(table.get("threshold"), (3,))
        rate = array(table.get("probability"), (4, 4))
        if np.any(np.diff(cut) < 0) or rate.max() > 1:
            raise ValueError("Invalid reference thresholds or detection rates")
        inputs["table"] = dict(threshold=cut.tolist(), probability=rate.tolist())
    return {"inputs": inputs, "prompt": (
        "For each mouse cortex cell use area in square micrometers and guide counts "
        "in marker order. Predict the probability of measuring at least one molecule "
        "for each target. An optional independent table gives rates by increasing area "
        "quartile with inclusive upper thresholds. Return probabilities as [cell][target] "
        "in input order, each in [0,1]. They need not sum to one.")}


def baseline(data: dict) -> dict:
    x = prepare(data)["inputs"]
    if "table" in x:
        table = x["table"]
        group = np.searchsorted(table["threshold"], x["area"], side="left")
        p = np.asarray(table["probability"])[group]
    else:
        # Preserve the original marker ranking with a bounded, uncalibrated scale.
        w = marker(np.asarray(x["guide"]))
        p = w / (w + 1)
    return {"probabilities": p.tolist()}


def score(reference: dict, prediction: dict) -> dict:
    shape = (len(reference.get("counts", [])), 4)
    counts = array(reference.get("counts"), shape)
    p = array(prediction.get("probabilities"), shape)
    if np.any(counts % 1) or p.max() > 1:
        raise ValueError("Expected integer counts and probabilities in [0,1]")
    rows = {}
    for gene, y, prob in zip(TARGET, counts.T >= 1, p.T):
        mixed = bool(y.any() and not y.all())
        rows[gene] = dict(auc=float(roc_auc_score(y, prob)) if mixed else None,
                          ap=float(average_precision_score(y, prob)) if y.any() else None,
                          prevalence=float(y.mean()), brier=float(((y-prob)**2).mean()),
                          positives=int(y.sum()))
    macro = {}
    for key in ("auc", "ap", "prevalence", "brier"):
        vals = [row[key] for row in rows.values()]
        macro[key] = None if None in vals else float(np.mean(vals))
    return {"by_gene": rows, "macro": macro}
