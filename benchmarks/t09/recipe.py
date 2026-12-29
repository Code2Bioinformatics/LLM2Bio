"""Rank clones by observed monocyte percentage among two late lineages."""

import numpy as np
from scipy.special import expit
from scipy.stats import rankdata

MONO = "Csf1r Irf8 Klf4 Ly86 Fcgr1 Ctss Cx3cr1".split()
NEUT = "Csf3r Gfi1 Elane Mpo Prtn3 Cebpe Ngp".split()


def prepare(data: dict) -> dict:
    mode = data.get("mode", "all")
    if mode not in ("one", "all") or not data["clones"]:
        raise ValueError("Expected one or more clones and mode one or all")
    rows = []
    for clone in data["clones"]:
        x = np.asarray(clone, float)
        if (x.ndim != 2 or not len(x) or x.shape[1] != 14
                or not np.isfinite(x).all() or (x < 0).any()):
            raise ValueError("Expected nonnegative day 2 expression with 14 columns")
        if mode == "one":
            x = x[:1]
        row = {"mean_log1p": np.log1p(x).mean(axis=0).round(3).tolist()}
        if mode == "all":
            detected = (x > 0).reshape(len(x), 2, 7).mean(axis=(0, 2))
            row.update(detected_pct=(100 * detected).round(1).tolist(), cells=len(x))
        rows.append(row)
    return {
        "prompt": "For each mouse hematopoietic clone, estimate monocytes as a percentage "
                  "of pooled day 4 and 6 monocytes plus neutrophils. Day 2 undifferentiated "
                  "expression uses monocyte markers then neutrophil markers. Detection "
                  "percentages, when shown, follow this group order. Ties are allowed. "
                  'Return {"percent": [...]} with values from 0 to 100 in clone order.',
        "inputs": {"monocyte": MONO.copy(), "neutrophil": NEUT.copy(), "rows": rows},
    }


def baseline(data: dict) -> dict:
    rows = prepare(data)["inputs"]["rows"]
    x = np.array([r["mean_log1p"] for r in rows])
    contrast = x[:, :7].mean(axis=1) - x[:, 7:].mean(axis=1)
    return {"percent": (100 * expit(contrast)).tolist()}


def score(reference: dict, prediction: dict) -> dict:
    counts = np.asarray(reference["descendants"], float)
    pred = prediction.get("percent")
    if (counts.ndim != 2 or counts.shape[1] != 2 or not len(counts)
            or not np.isfinite(counts).all() or (counts < 0).any()
            or (counts != np.floor(counts)).any() or (counts.sum(axis=1) < 5).any()):
        raise ValueError("Each clone requires two counts totaling at least five")
    if (not isinstance(pred, list) or len(pred) != len(counts)
            or any(type(v) not in (int, float) or not 0 <= v <= 100 for v in pred)):
        raise ValueError("Expected one percentage in [0, 100] per clone")
    target = counts[:, 0] / counts.sum(axis=1)
    rho = None
    if np.ptp(target) and np.ptp(pred):
        rho = float(np.corrcoef(rankdata(target), rankdata(pred))[0, 1])
    # Mann-Whitney form of AUROC, using average ranks for prediction ties.
    mask = target != 0.5
    positive = target[mask] > 0.5
    n = int(positive.sum())
    m = len(positive) - n
    auc = None
    if n and m:
        total = rankdata(np.asarray(pred)[mask])[positive].sum()
        auc = float((total - n * (n + 1) / 2) / (n * m))
    return {"spearman": rho, "auroc": auc, "n_auc": n + m}
