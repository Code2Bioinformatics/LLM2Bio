"""Shared preprocessing for the two osmFISH tasks."""
import numpy as np

TARGET = ["Gad2", "Aldoc", "Plp1", "Tbr1"]
GUIDE = ["Slc32a1", "Rorb", "Syt6", "Gfap", "Mfge8", "Sox10", "Pdgfra", "Hexb"]


def array(value, shape):
    x = np.asarray(value)
    if (x.shape != shape or x.dtype.kind not in "iuf" or not x.size
            or not np.isfinite(x).all() or x.min() < 0 or x.max() > 1e100):
        raise ValueError(f"Expected finite nonnegative numeric array of shape {shape}")
    return x.astype(float)


def marker(g):
    return 1 + np.stack([g[..., 0], g[..., 3] + g[..., 4],
                         g[..., 5], g[..., 1] + g[..., 2]], axis=-1)


def split(xy, area, counts):
    """Build both challenges from valid rows, with unrounded micrometer coordinates."""
    n = len(area)
    xy = array(xy, (n, 2))
    area = array(area, (n,))
    counts = array(counts, (n, 12))
    if area.min() <= 0 or np.any(counts % 1):
        raise ValueError("Expected positive areas and integer molecule counts")
    _, first, inverse = np.unique(xy, axis=0, return_index=True, return_inverse=True)
    representative = first[inverse.ravel()]
    if np.any(area != area[representative]) or np.any(counts != counts[representative]):
        raise ValueError("Conflicting observations at identical coordinates")
    idx = np.sort(first)
    pos = np.floor(xy / 40)
    bins, sizes = np.unique(pos[idx], axis=0, return_counts=True)
    rng = np.random.default_rng(217734)
    keep = rng.permutation(bins[sizes == 4])
    if not len(keep):
        raise ValueError("No four-cell bins after deduplication")
    ids = np.stack([rng.permutation(idx[(pos[idx] == b).all(axis=1)]) for b in keep])
    flat = rng.permutation(ids.ravel())
    area = area.round(1)
    fine = counts[ids, :4].transpose(0, 2, 1)
    grid = dict(mode="C", area=area[ids].tolist(), local=(xy[ids] - 40*keep[:, None]).tolist(),
                guide=counts[ids, 4:].tolist(), total=fine.sum(-1).tolist())
    cells = dict(area=area[flat].tolist(), guide=counts[flat, 4:].tolist())
    return ((grid, {"counts": fine.tolist()}), (cells, {"counts": counts[flat, :4].tolist()}))
