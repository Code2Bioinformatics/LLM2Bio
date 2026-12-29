"""Allocate known totals to subregions, paired spots or cells."""
import numpy as np

from .osm import GUIDE, TARGET, array, marker

GRID = ["cells", "ATF3", "TNC", "S100A10", "DCX"]
PAIR = ["UMI", "EPCAM+KRT19", "COL1A1+DCN", "PTPRC+CD3D", "ADIPOQ+PLIN1"]


def prepare(data: dict) -> dict:
    mode = data.get("mode")
    inputs = {"mode": mode}
    if mode == "A":
        n = len(data.get("region", []))
        grid = array(data.get("region"), (n, 5, 3, 3))
        inputs.update(region=grid.tolist(), channels=GRID, targets=GRID)
        if "density" in data:
            d = array(data["density"], (n, 4))
            if np.any(d.sum(1) != grid[:, 0, 1, 1]):
                raise ValueError("Fine cell counts must sum to central density")
            inputs.update(density=d.tolist(), targets=GRID[1:])
        task = ("Split each central total in the channel-wise 3x3 grids into "
                "upper left, upper right, lower left, lower right quadrants. "
                "Optional density lists measured cell counts in that order.")
    elif mode == "B":
        tiles = np.asarray(data.get("tiles"))
        if tiles.ndim != 5 or tiles.shape[1] != 2 or tiles.shape[-1] != 3:
            raise ValueError("Expected two RGB tiles per pair")
        rgb = array(tiles, tiles.shape)
        if np.any(rgb > 255) or np.any(rgb % 1):
            raise ValueError("Expected RGB bytes")
        total = array(data.get("total"), (len(rgb), 5))
        inputs.update(tiles=rgb.astype(int).tolist(), total=total.tolist(), targets=PAIR)
        task = ("Use paired H&E RGB crops to divide pooled UMI and marker sums "
                "between the two spots in crop order.")
    elif mode == "C":
        n = len(data.get("area", []))
        area = array(data.get("area"), (n, 4))
        local = array(data.get("local"), (n, 4, 2))
        if area.min() <= 0 or local.max() >= 40:
            raise ValueError("Expected positive areas and coordinates in [0,40)")
        total = array(data.get("total"), (n, 4))
        inputs.update(area=area.tolist(), local=local.tolist(), total=total.tolist(), targets=TARGET)
        if "guide" in data:
            inputs.update(guide=array(data["guide"], (n, 4, 8)).tolist(), markers=GUIDE)
        task = ("Divide mouse cortex target totals among four cells in order using "
                "local xy in micrometers, area in square micrometers and any marker counts.")
    else:
        raise ValueError("Expected mode A, B or C")
    return {"prompt": task + " Return weights as [case][target][part], nonnegative "
            "and in input order. All-zero rows mean equal shares.", "inputs": inputs}


def _interpolate(x):
    # Evaluate bilinear interpolation at offsets of one quarter grid step.
    return np.stack([(9*x[..., 1, 1] + 3*(x[..., i, 1] + x[..., 1, j]) + x[..., i, j])/16
                     for i in (0, 2) for j in (0, 2)], axis=-1)


def baseline(data: dict) -> dict:
    x = prepare(data)["inputs"]
    if x["mode"] == "A":
        grid = np.asarray(x["region"])
        if "density" in x:
            rates = grid[:, 1:] / np.maximum(grid[:, :1], 1)
            w = _interpolate(rates) * np.asarray(x["density"])[:, None]
        else:
            w = _interpolate(grid)
    elif x["mode"] == "B":
        od = -np.log((np.asarray(x["tiles"]) + 1.) / 256).mean(axis=(2, 3, 4))
        w = np.repeat(od[:, None], 5, axis=1)
    elif "guide" in x:
        w = marker(np.asarray(x["guide"])).transpose(0, 2, 1)
    else:
        w = np.repeat(np.asarray(x["area"])[:, None], 4, axis=1)
    return {"weights": w.tolist()}


def _share(x):
    s = x.sum(-1, keepdims=True)
    return np.divide(x, s, out=np.full_like(x, 1/x.shape[-1], dtype=float), where=s > 0)


def _metrics(y, p):
    mass = y.sum(-1)
    p = _share(p) * mass[:, None]
    e = y - y.mean(1, keepdims=True)
    f = p - p.mean(1, keepdims=True)
    base = float(np.sum(e**2))
    sse = float(np.sum((y-p)**2))
    i, j = np.triu_indices(y.shape[1], 1)
    d, q = y[:, i]-y[:, j], p[:, i]-p[:, j]
    q[abs(q) < 1e-8] = 0
    hit = (0.5 + 0.5*np.sign(d)*np.sign(q))[d != 0]
    top = _share(abs(p - p.max(1, keepdims=True)) < 1e-8)
    wins = (top * (y == y.max(1, keepdims=True))).sum(1)[np.ptp(y, axis=1) > 0]
    mae = abs(_share(y)-_share(p))[mass > 0]
    return dict(skill=1-sse/base if base else None, sse=sse, uniform_sse=base,
                direction=float(hit.mean()) if hit.size else None,
                top1=float(wins.mean()) if wins.size else None,
                share_mae=float(mae.mean()) if mae.size else None,
                residual=float(np.corrcoef(e.ravel(), f.ravel())[0, 1])
                if min(e.std(), f.std()) > 1e-10 else None)


def score(reference: dict, prediction: dict) -> dict:
    counts = np.asarray(reference.get("counts"))
    if counts.ndim != 3 or counts.shape[1:] not in ((4, 4), (5, 4), (5, 2)):
        raise ValueError("Expected case by target by part counts")
    y = array(counts, counts.shape)
    if np.any(y % 1):
        raise ValueError("Expected integer counts")
    w = array(prediction.get("weights"), y.shape)
    rows = [_metrics(a, b) for a, b in zip(y.swapaxes(0, 1), w.swapaxes(0, 1))]
    macro = {}
    for key in ("skill", "direction", "top1", "share_mae", "residual"):
        values = [r[key] for r in rows[-4:] if r[key] is not None]
        macro[key] = float(np.mean(values)) if values else None
    return {"by_target": rows, "macro_genes": macro,
            "pooled_genes": _metrics(y[:, -4:].reshape(-1, y.shape[-1]),
                                     w[:, -4:].reshape(-1, w.shape[-1]))}
