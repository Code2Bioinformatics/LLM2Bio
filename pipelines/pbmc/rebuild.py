"""Retrieve verified 10x archives and reproduce the PBMC split in memory."""
import hashlib
import json
from pathlib import Path
import tarfile
from urllib.request import Request, urlopen

import numpy as np


CODES = "BMTN"
SEED = 230661
BASE_URL = "https://cf.10xgenomics.com/samples/cell-exp/1.1.0"
# Name, archive bytes, cell count, nonzero entries and archive SHA-256.
SOURCES = (
    ("b_cells", 18002076, 10085, 5334578,
     "fdc8a77c9bfc0e78c378850df5caa77cf54352c3e6f82eea8acc35032089a622"),
    ("cd14_monocytes", 4222751, 2612, 1200340,
     "dcdc45e252a838b46c4d3672647218602f817904fc933ae12178ba9a3fa48b99"),
    ("cd4_t_helper", 21044780, 11213, 6317611,
     "3dd88aa2e33f5f833eef265fd32f564cdb81703c2e391703b0648f808d06ee93"),
    ("cd56_nk", 20049592, 8385, 6130468,
     "17765693a1a67ce4e3b069c415d348702029a13a9dbc19885433397140cb5e00"),
)
PANEL = (
    "CD79A MS4A1 CD79B CD74 CD37 HLA-DRA".split(),
    "LYZ S100A8 S100A9 CTSS FCN1 LST1".split(),
    "CD3D CD3E IL7R TRAC LTB CD2".split(),
    "NKG7 GNLY PRF1 KLRD1 GZMB CST7".split(),
)
SPLIT_SHA = "80f121ca40f70d3913a82e3afb3ffc44b6c9fed9c4b6f5d1459b6ed2dead5a2d"
DESIGN_SHA = "ca820d438995912ede8183a237db2634cc71c01429a5ad7e014e8dfb10a8f44d"


def digest(value):
    """Hash a canonical JSON value independently of platform and array headers."""
    content = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(content.encode("ascii")).hexdigest()


def file_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def archives(directory, download):
    """Only --download permits network requests. Never unpack an archive to disk."""
    if download:
        directory.mkdir()
    manifest = {}
    paths = []
    for name, size, cells, nonzero, expected in SOURCES:
        filename = f"{name}_filtered_gene_bc_matrices.tar.gz"
        url = f"{BASE_URL}/{name}/{filename}"
        path = directory / f"{name}.tar.gz"
        if download:
            print(f"Downloading {name} from 10x Genomics", flush=True)
            request = Request(url, headers={
                "User-Agent": "LLM2Bio/0.1.0 (+https://github.com/Code2Bioinformatics/LLM2Bio)",
                "Accept": "application/octet-stream, */*",
            })
            with urlopen(request, timeout=90) as response:
                content = response.read(size + 1)
            if len(content) != size or hashlib.sha256(content).hexdigest() != expected:
                raise ValueError(f"Unexpected size or SHA-256 for {url}")
            with path.open("xb") as stream:
                stream.write(content)
        elif not path.is_file():
            path = directory / filename
        if not path.is_file():
            raise ValueError(f"Missing {name}.tar.gz or {filename} in {directory}")
        if path.stat().st_size != size or file_hash(path) != expected:
            raise ValueError(f"Unexpected archive size or SHA-256 for {path.name}")
        manifest[name] = dict(url=url, sha256=expected, bytes=size, cells=cells, nonzero=nonzero)
        paths.append(path)
    return paths, manifest


def read_matrix(stream, positions, n_cells, nonzero):
    """Read verified Matrix Market triplets in blocks, keeping only the marker rows."""
    line = stream.readline()
    while line.startswith(b"%"):
        line = stream.readline()
    if tuple(map(int, line.split())) != (32738, n_cells, nonzero):
        raise ValueError("Unexpected matrix dimensions")
    lookup = np.full(32739, -1, dtype=int)
    lookup[np.array(positions) + 1] = np.arange(len(positions))
    counts = np.zeros((n_cells, len(positions)), dtype=np.int64)
    seen = 0
    while chunk := stream.read(2**20):
        # Complete the current line before parsing a block.
        if not chunk.endswith(b"\n"):
            chunk += stream.readline()
        block = np.fromstring(chunk, sep=" ", dtype=np.int64).reshape(-1, 3)
        seen += len(block)
        column = lookup[block[:, 0]]
        keep = column >= 0
        np.add.at(counts, (block[keep, 1] - 1, column[keep]), block[keep, 2])
    if seen != nonzero:
        raise ValueError("Incomplete matrix")
    return counts


def extract(paths):
    """Resolve unambiguous symbols once and validate the common feature order."""
    first_symbols = None
    matrices = []
    for path, (name, _, cells, nnz, _) in zip(paths, SOURCES, strict=True):
        print(f"Reading {name}", flush=True)
        found = set()
        with tarfile.open(path, mode="r:gz") as archive:
            for member in archive:
                if not member.isfile():
                    continue
                leaf = Path(member.name).name
                found.add(leaf)
                with archive.extractfile(member) as stream:
                    if leaf == "barcodes.tsv":
                        barcodes = stream.read().splitlines()
                        if len(set(barcodes)) != cells or len(barcodes) != cells:
                            raise ValueError("Unexpected or duplicate barcodes in a library")
                    elif leaf == "genes.tsv":
                        symbols = [line.decode().strip().split("\t")[1] for line in stream]
                        if first_symbols is None:
                            first_symbols = symbols
                            panel = [(gene, g) for g, genes in enumerate(PANEL)
                                     for gene in genes if symbols.count(gene) == 1]
                            positions = [symbols.index(gene) for gene, _ in panel]
                        if symbols != first_symbols or len(symbols) != 32738:
                            raise ValueError("Unexpected feature order")
                    elif leaf == "matrix.mtx":
                        if "genes.tsv" not in found:
                            raise ValueError("Unexpected member order")
                        matrices.append(read_matrix(stream, positions, cells, nnz))
        if found != {"barcodes.tsv", "genes.tsv", "matrix.mtx"}:
            raise ValueError(f"Unexpected archive contents for {name}")
    genes, groups = zip(*panel)
    return matrices, np.array(genes), np.array(groups)


def prepare(paths):
    """Keep the original order of every RNG call, including the final gene shuffle."""
    matrices, genes, groups = extract(paths)
    rng = np.random.default_rng(SEED)
    perm = [rng.permutation(len(x)) for x in matrices]
    split = []
    candidates = []
    for k, indices in enumerate(perm):
        split.extend([k, int(i), "reference", CODES[k]] for i in indices[:512])
        candidates.extend((k, i) for i in indices[512:576])
    reference = np.vstack([x[p[:512]] for x, p in zip(matrices, perm, strict=True)])
    means = reference.reshape(4, 512, -1).mean(1).round(3)
    single, labels = [], []
    for row, j in enumerate(rng.permutation(len(candidates))):
        k, i = candidates[j]
        split.append([k, int(i), "single", str(row)])
        single.append(matrices[k][i])
        labels.append(k)

    draws = []
    for n in (8, 20):
        for alpha in (0.5, 3.0):
            for _ in range(30):
                probabilities = rng.dirichlet(np.full(4, alpha))
                draws.append((n, alpha, rng.multinomial(n, probabilities)))
    offset = np.full(4, 576)
    sizes, mixtures, truth, concentrations = [], [], [], []
    for row, j in enumerate(rng.permutation(len(draws))):
        n, alpha, counts = draws[j]
        pooled = np.zeros(len(genes), dtype=np.int64)
        for k, count in enumerate(counts):
            indices = perm[k][offset[k]:offset[k] + count]
            if len(indices) != count:
                raise ValueError("Insufficient cells")
            pooled += matrices[k][indices].sum(axis=0)
            split.extend([k, int(i), "pool", str(row)] for i in indices)
            offset[k] += count
        sizes.append(n)
        concentrations.append(alpha)
        mixtures.append(pooled)
        truth.append(counts)
    if len(split) != 3984 or len({(r[0], r[1]) for r in split}) != len(split):
        raise ValueError("Cell count or disjointness check failed")
    if digest(split) != SPLIT_SHA:
        raise ValueError("The reconstructed split differs from the original")
    design = dict(reference=reference, means=means, genes=genes, groups=groups,
                  order=rng.permutation(len(genes)), singles=np.stack(single),
                  ys=np.array(labels), mx=np.stack(mixtures), ym=np.stack(truth),
                  alpha=np.array(concentrations))
    if digest({k: v.tolist() for k, v in design.items()}) != DESIGN_SHA:
        raise ValueError("The reconstructed design differs from the original")
    design["n"] = np.array(sizes)
    return design
