"""Read the pinned loom matrix and rebuild both osmFISH experiments in memory."""
import hashlib
import io
import json
from urllib.request import Request, urlopen

import h5py
import numpy as np

FILENAME = "osmFISH_SScortex_mouse_all_cells.loom"
URL = "https://linnarssonlab.org/osmFISH/" + FILENAME
SIZE = 1_120_947
SOURCE_SHA = "6153b56b300280e0cbd2eb45377eea4a5e85606bed739c96eb02feee5f53bc63"
DESIGN_SHA = "5f30589105f9f1ab949c18bdfe8e40577f243934acea3cd94102c2699d85b8f2"
SEED = 217734
TARGETS = ["Gad2", "Aldoc", "Plp1", "Tbr1"]
GUIDES = ["Slc32a1", "Rorb", "Syt6", "Gfap", "Mfge8", "Sox10", "Pdgfra", "Hexb"]


def digest(value):
    text = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False,
                      default=lambda array: array.tolist())
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def read_source(path, download=False):
    """Check the exact bytes before parsing HDF5 or saving a downloaded copy."""
    if download:
        request = Request(URL, headers={"User-Agent": "LLM2Bio/0.1.0"})
        with urlopen(request, timeout=45) as response:
            raw = response.read(SIZE + 1)
    else:
        if path.is_dir():
            path = path / FILENAME
        with path.open("rb") as source:
            raw = source.read(SIZE + 1)
    if len(raw) != SIZE or hashlib.sha256(raw).hexdigest() != SOURCE_SHA:
        raise ValueError(f"Expected the original {FILENAME} with SHA-256 {SOURCE_SHA}")
    if download:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as target:
            target.write(raw)
    with h5py.File(io.BytesIO(raw), "r") as loom:
        attrs = loom["col_attrs"]
        valid = attrs["Valid"][:] == 1
        xy = np.column_stack([attrs[c][:] for c in ("X", "Y")])[valid]
        area = attrs["size_um2"][:][valid]
        genes = loom["row_attrs/Gene"].asstr()[:].tolist()
        counts = loom["matrix"][:].T[valid]
    return xy, area, counts, genes


def reference_table(area, panel, remaining):
    a = area[remaining]
    threshold = np.quantile(a, [0.25, 0.5, 0.75]).round(1)
    group = np.searchsorted(threshold, a, side="left")
    y = panel[remaining, :4]
    parts = [y[group == i] for i in range(4)]
    return dict(area=a, guide=panel[remaining, 4:], truth=y, threshold=threshold,
                counts=np.bincount(group),
                means=np.stack([part.mean(0) for part in parts]).round(2),
                percent=np.stack([(part > 0).mean(0) * 100 for part in parts]).round(1))


def prepare(xy, area, counts, genes):
    """Keep the first source row per exact position, then bin in micrometers."""
    _, first, inverse, copies = np.unique(
        xy, axis=0, return_index=True, return_inverse=True, return_counts=True)
    representative = first[inverse.ravel()]
    if not (np.array_equal(area, area[representative])
            and np.array_equal(counts, counts[representative])):
        raise ValueError("Repeated positions disagree on area or molecule counts")
    if (len(xy), len(first), (copies == 2).sum(), counts.shape[1]) != (4839, 4363, 476, 33):
        raise ValueError("Unexpected osmFISH dimensions or duplicate structure")
    retained = np.sort(first)
    panel = counts[:, [genes.index(gene) for gene in TARGETS + GUIDES]]
    area = area.astype(float).round(1)
    microns = xy * 0.065
    pos = np.floor(microns / 40).astype(int)
    bins, sizes = np.unique(pos[retained], axis=0, return_counts=True)
    bins = bins[sizes == 4]
    if len(bins) != 217:
        raise ValueError("Expected 217 bins with four distinct positions")
    rng = np.random.default_rng(SEED)
    ordered = bins[rng.permutation(len(bins))]
    selected = np.stack([
        rng.permutation(retained[(pos[retained] == b).all(axis=1)]) for b in ordered
    ])
    bands = np.searchsorted(np.quantile(bins[:, 1], [0.2, 0.4, 0.6, 0.8]), ordered[:, 1])
    # A bin was present before deduplication iff it also had four original rows.
    common = (copies[inverse.ravel()[selected]] == 1).all(axis=1)
    truth = panel[selected, :4].transpose(0, 2, 1)
    grid = dict(area=area[selected], local=(microns[selected] - 40 * ordered[:, None]).round(1),
                guide=panel[selected, 4:], total=truth.sum(-1), truth=truth,
                band=bands, common=common)

    order = rng.permutation(selected.size)
    rows = selected.ravel()[order]
    cells = dict(area=area[rows], guide=panel[rows, 4:], truth=panel[rows, :4],
                 band=bands.repeat(4)[order], common=common.repeat(4)[order])
    remaining = np.setdiff1d(retained, rows)
    data = dict(grid=grid, cells=cells, reference=reference_table(area, panel, remaining))
    if digest(data) != DESIGN_SHA:
        raise ValueError("Rebuilt fields, split or row order differ from the recorded design")
    return data
