"""Fixed marker panels for endocrine and immune cell annotation."""

import numpy as np

PANELS = {
    "islet": {
        "alpha": "TTR IRX2 GC TM4SF4 CRYBA2 LOXL4 GPX3 FAP",
        "beta": "IAPP DLK1 G6PC2 HADH NPTX2 PDX1 NKX6-1 MAFA",
        "delta": "RBP4 HHEX LEPR GHSR RGS2 SEC11C BCHE SLC38A1",
        "PP": "SERTM1 SLITRK6 SPOCK1 ABCC9 STMN2 SLC6A4 ETV1 CHRM3",
    },
    "immune": {
        "B": "CD79A MS4A1 CD79B CD74 CD37 HLA-DRA",
        "M": "LYZ S100A8 S100A9 CTSS FCN1 LST1",
        "T": "CD3D CD3E IL7R TRAC LTB CD2",
        "N": "NKG7 GNLY PRF1 KLRD1 GZMB CST7",
    },
}


def _features(data):
    panel = PANELS[data["tissue"]]
    genes = data["genes"]
    x = np.asarray(data["expression"], dtype=float)
    if (x.ndim != 2 or not len(x) or x.shape[1] != len(genes)
            or len(set(genes)) != len(genes) or not np.isfinite(x).all() or (x < 0).any()):
        raise ValueError("Expected nonnegative cell rows and unique gene columns")
    keep = np.ones(len(genes), bool)
    if data["tissue"] == "islet":
        x = np.log1p(x)
        sd = x.std(axis=0)
        keep = sd > 0
        x = ((x - x.mean(axis=0)) / np.where(keep, sd, 1)).clip(-3, 3).round(2)
    elif (x != np.floor(x)).any():
        raise ValueError("Expected integer UMI counts")
    columns, means, groups = {}, {}, {}
    for label, markers in panel.items():
        group = [g for g in markers.split() if g in genes and keep[genes.index(g)]]
        if not group:
            raise ValueError(f"No usable marker for {label}")
        groups[label] = group
        values = x[:, [genes.index(g) for g in group]]
        columns.update(zip(group, values.T.tolist()))
        means[label] = values.mean(axis=1).tolist()
    return columns, means, groups


def prepare(data: dict) -> dict:
    columns, means, groups = _features(data)
    inputs = {"columns": dict(sorted(columns.items()))}
    if data["tissue"] == "islet":
        task = "Assign human endocrine cells to alpha, beta, delta or PP from marker z scores."
        inputs.update(groups=groups, means=means)
    else:
        task = ("Infer blood cell source from UMI counts. B = B cell, M = CD14 monocyte, "
                "T = CD4 helper T cell, N = natural killer cell.")
    return {"prompt": task + ' Each column follows cell order. Return {"labels": [...]} in order.',
            "inputs": inputs}


def baseline(data: dict) -> dict:
    _, means, _ = _features(data)
    best = np.argmax(list(means.values()), axis=0)
    return {"labels": [list(means)[i] for i in best]}


def score(reference: dict, prediction: dict) -> dict:
    classes = list(PANELS[reference["tissue"]])
    truth = reference["labels"]
    pred = prediction.get("labels")
    if not truth or not isinstance(pred, list) or len(pred) != len(truth):
        raise ValueError("Expected one prediction per reference cell")
    # Last column counts invalid calls as misses.
    table = np.zeros((len(classes), len(classes) + 1), dtype=int)
    for y, p in zip(truth, pred):
        table[classes.index(y), classes.index(p) if p in classes else -1] += 1
    tp = table.diagonal()
    support = table.sum(axis=1)
    f1 = 2 * tp / np.maximum(1, support + table[:, :-1].sum(axis=0))
    return {"accuracy": float(tp.sum() / len(truth)), "macro_f1": float(f1.mean()),
            "recall": (tp / np.maximum(1, support)).tolist(), "classes": classes,
            "confusion": table.tolist(), "invalid": int(table[:, -1].sum())}
