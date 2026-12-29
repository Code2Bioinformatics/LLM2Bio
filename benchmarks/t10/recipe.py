"""Anonymous phase tables, terminal displacement and split-count reproducibility."""

import numpy as np
from scipy.stats import rankdata


def _matrix(value):
    x = np.asarray(value, dtype=float)
    if x.ndim != 2 or not x.size or not np.isfinite(x).all():
        raise ValueError("Expected a nonempty finite matrix")
    return x


def _layers(data):
    s, u = (_matrix(data.get(key)) for key in ("s", "u"))
    if s.shape != u.shape or min(s.min(), u.min()) < 0:
        raise ValueError("Expected aligned nonnegative S and U layers")
    return s, u


def _targets(data, n):
    ix = np.asarray(data.get("targets", list(range(n))))
    if (ix.ndim != 1 or not ix.size or ix.dtype.kind not in "iu"
            or ix.min() < 0 or ix.max() >= n or len(set(ix)) != ix.size):
        raise ValueError("Expected unique zero-based target indices")
    return ix


def _local(s, u, ix):
    n = len(s)
    ranks = (rankdata(np.stack([s, u], -1), axis=0) - 0.5) * 100 / n
    k = max(1, int(n * 0.05)) - 1
    table = []
    for i in ix:
        row = []
        for j in range(s.shape[1]):
            dist = abs(s[:, j] - s[i, j])
            mask = dist <= np.partition(dist, k)[k]
            values = u[mask, j]
            mid = (values < u[i, j]).mean() + 0.5 * (values == u[i, j]).mean()
            quartiles = np.quantile(ranks[mask, j, 1], [0.25, 0.75])
            row.append([*ranks[i, j], 100 * mid, *quartiles])
        table.append(row)
    return np.asarray(table)


def _ratio(a, b):
    return np.divide(a, b, out=np.zeros_like(a, dtype=float), where=b > 0)


def _share(s, u):
    return _ratio(u.sum(0), (s + u).sum(0))


def _table(data):
    s, u = _layers(data)
    ix = _targets(data, len(s))
    mode = data.get("mode", "global")
    if mode == "local":
        return _local(s, u, ix), "S and U percentiles, local U percentile, local Q1 and Q3 of global U percentiles"
    if mode == "global":
        pair = np.stack([s, u], -1)
        if np.any(pair.mean(0) <= 0):
            raise ValueError("Global scaling needs positive means")
        return 100 * pair[ix] / pair.mean(0), "S and U as percentages of separate column means"
    if mode == "tile":
        p = _share(s, u)
        a = _ratio(s, (s + u) * (1 - p))
        b = _ratio(u, (s + u) * p)
        return 100 * np.stack([a[ix], b[ix]], -1), "S and U shares as percentages of section shares"
    raise ValueError("Expected global, local or tile mode")


def prepare(data: dict) -> dict:
    table, fields = _table(data)
    goal = ("relative U enrichment in each tile" if data.get("mode") == "tile"
            else "short-term change in spliced expression")
    return {
        "prompt": f"Estimate {goal}. S means spliced and U unspliced. Each anonymous "
                  f"gene shows {fields}. Compare U with its expected level given S. "
                  "Return vectors, one row per target in gene order, using integers "
                  "from -2 (strongly negative) through 0 (unclear) to 2 (strongly positive).",
        "inputs": {"rows": np.rint(table).astype(int).tolist()},
    }


def baseline(data: dict) -> dict:
    table = np.asarray(prepare(data)["inputs"]["rows"])
    if data.get("mode") == "local":
        d = table[..., 2] - 50
    else:
        d = table[..., 1] - table[..., 0]
    return {"vectors": (np.sign(d) * np.digitize(abs(d), [10, 50])).tolist()}


def score(reference: dict, prediction: dict) -> dict:
    y, x = (_matrix(obj.get("vectors")) for obj in (reference, prediction))
    if x.shape != y.shape or not np.isin(x, [-2, -1, 0, 1, 2]).all():
        raise ValueError("Expected one ordinal score per target and gene")
    y = _ratio(y, abs(y).max(1, keepdims=True))
    norm = np.linalg.norm(y, axis=1) * np.linalg.norm(x, axis=1)
    cosine = _ratio((y * x).sum(1), norm)
    sign = (np.sign(x) * np.sign(y) + 1) / 2
    return {"mean_cosine": float(cosine.mean()), "positive_fraction": float((cosine > 0).mean()),
            "sign_accuracy": float(sign.mean())}


def terminal_reference(data, labels):
    """Use smoothed S and a private annotation vector in background row order."""
    s, _ = _layers(data)
    labels = np.asarray(labels)
    if labels.shape != (len(s),):
        raise ValueError("Expected one cell type per row")
    z = _ratio(s - s.mean(0), s.std(0))
    vectors = []
    for i in _targets(data, len(s)):
        distance = ((z - z[i]) ** 2).sum(1)
        distance[i] = np.inf
        neighbors = np.argsort(distance, kind="stable")[:min(30, len(s) - 1)]
        rows = max((neighbors[labels[neighbors] == t] for t in ("Alpha", "Beta")), key=len)
        if labels[i] != "Pre-endocrine" or not rows.size:
            raise ValueError("Target needs a pre-endocrine label and terminal neighbors")
        vectors.append((z[rows].mean(0) - z[i]).tolist())
    return {"vectors": vectors}


def split_tiles(counts, seed=104038):
    """Thin pre-aggregated count matrices and keep the second half private."""
    rng = np.random.default_rng(seed)
    layers = _layers(counts)
    if any(np.any(x != np.floor(x)) for x in layers):
        raise ValueError("Expected integer molecule counts")
    s, u = (rng.binomial(x.astype(int), 0.5) for x in layers)
    a, b = layers[0] - s, layers[1] - u
    p = _share(a, b)
    residual = _ratio(b - p * (a + b), np.sqrt(p * (1 - p) * (a + b)))
    ix = _targets(counts, len(s))
    return ({"s": s.tolist(), "u": u.tolist(), "targets": ix.tolist(), "mode": "tile"},
            {"vectors": residual[ix].tolist()})


def simulate(seed=113487):
    """Return one periodic noisy background and its private analytic derivative."""
    rng = np.random.default_rng(seed)
    t = np.arange(1200)[:, None] * (2 * np.pi / 1200)
    rate = rng.uniform(35, 85, 8)
    beta, gamma = rng.uniform(0.65, 1.5, 8), rng.uniform(0.5, 1.5, 8)
    omega = rng.integers(1, 5, 8)
    phase = rng.uniform(0, 2 * np.pi, 8)
    wave = rate * rng.uniform(0.45, 0.92, 8) * np.exp(1j * (t * omega + phase))
    response = wave / (beta + 1j * omega)
    u = rate / beta + response.real
    s = rate / gamma + (beta * response / (gamma + 1j * omega)).real
    data = {"s": rng.poisson(s).tolist(), "u": rng.poisson(u).tolist()}
    ix = rng.choice(len(t), 12, replace=False)
    data["targets"] = ix.tolist()
    return data, {"vectors": ((beta * u - gamma * s) / s.std(0))[ix].tolist()}
