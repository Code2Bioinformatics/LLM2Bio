"""Estimate FUCCI phase from RNA marker modules."""

import numpy as np

MODULES = {
    "G1/S": "CCNE1 CCNE2 E2F1 CDC6 MCM2 MCM5 MCM6 PCNA",
    "S": "H4C3 H4C5 TYMS DHFR RPA2 CDC7 RRM2 FEN1",
    "G2": "CCNA2 CDK1 TOP2A CDC25C CENPF CCNB1 CCNB2 FOXM1",
    "M": "CDC20 UBE2C AURKB BIRC5 PLK1 TPX2 KIF2C PRC1",
}
FIVE = ["CDK1", "UBE2C", "TOP2A", "H4C5", "H4C3"]


def prepare(data: dict) -> dict:
    genes = data["genes"]
    x = np.asarray(data["counts"], float)
    totals = np.asarray(data["library_sizes"], float)
    if (x.ndim != 2 or x.shape[1] != len(genes) or len(set(genes)) != len(genes)
            or not len(x) or not np.isfinite(x).all() or (x < 0).any()
            or totals.shape != (len(x),) or not np.isfinite(totals).all()
            or (totals <= 0).any() or (totals < x.sum(axis=1)).any()):
        raise ValueError("Expected cell by gene counts and positive full library sizes")
    logged = np.log1p(x / totals[:, None] * 10000)
    sd = logged.std(axis=0)
    z = (logged - logged.mean(axis=0)) / np.where(sd > 0, sd, 1)
    available = {g: i for i, g in enumerate(genes) if sd[i] > 0}
    columns = {g: z[:, available[g]].round(3).tolist() for g in FIVE if g in available}
    groups = {}
    for stage, markers in MODULES.items():
        group = [g for g in markers.split() if g in available]
        if not group:
            raise ValueError(f"No variable marker for {stage}")
        groups[stage] = group
        idx = [available[g] for g in group]
        columns[stage + "_z"] = z[:, idx].clip(-3, 3).mean(1).round(3).tolist()
        columns[stage + "_detected"] = (x[:, idx] > 0).mean(1).round(3).tolist()
    return {
        "prompt": "Estimate human iPSC FUCCI phase in turns, increasing from early G1 "
                  "(0 or 1) through G1/S (0.375) and S/G2 (0.55). Use RNA z scores, "
                  "module means and detection fractions. Columns share cell order. "
                  'Return {"phase": [...]} in that order.',
        "inputs": {"groups": groups, "columns": columns},
    }


def baseline(data: dict) -> dict:
    """Use a circular weighted mean of approximate marker peaks."""
    cols = prepare(data)["inputs"]["columns"]
    weights = np.exp([cols[s + "_z"] for s in MODULES])
    peaks = np.array([0.375, 0.46, 0.70, 0.92])
    vector = np.exp(2j * np.pi * peaks) @ weights
    return {"phase": ((np.angle(vector) / (2 * np.pi)) % 1).tolist()}


def _valid(value):
    return type(value) in (float, int) and 0 <= value <= 1


def score(reference: dict, prediction: dict) -> dict:
    truth = reference["phase"]
    donors = reference.get("donors", [0] * len(truth))
    pred = prediction.get("phase")
    if not truth or len(donors) != len(truth) or not all(map(_valid, truth)):
        raise ValueError("Expected reference phases in [0, 1] and aligned donor IDs")
    if not isinstance(pred, list) or len(pred) != len(truth):
        raise ValueError("Expected one phase per cell")
    error = np.array([abs((p - y + 0.5) % 1 - 0.5) if _valid(p) else 0.5
                      for y, p in zip(truth, pred)])
    by_donor = {}
    for donor, e in zip(donors, error):
        by_donor.setdefault(donor, []).append(e)
    return {"donor_mae": float(np.mean([np.mean(v) for v in by_donor.values()])),
            "circular_mae": float(error.mean()), "median_error": float(np.median(error)),
            "within_0_1": float((error <= 0.1 + 1e-12).mean()),
            "invalid": sum(not _valid(p) for p in pred)}
