"""Eight-guide ablations and spatial baselines on the same osmFISH locations."""
import numpy as np
from scipy.stats import pearsonr
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from rebuild import TARGETS


def fractions(x):
    x = np.asarray(x, dtype=float)
    total = x.sum(axis=-1, keepdims=True)
    return np.divide(x, total, out=np.full_like(x, 0.25), where=total != 0)


def features(data):
    return np.log1p(np.concatenate((data["area"][..., None], data["guide"]), axis=-1))


def fit_predict(x, y, test, detection):
    """Fit on training locations only. Rows are cells and columns are genes."""
    if detection:
        penalty = "alpha" if "alpha" in LogisticRegression().get_params() else "C"
        return np.column_stack([
            make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, **{penalty: 1.0}))
            .fit(x, col > 0).predict_proba(test)[:, 1] for col in y.T
        ])
    model = make_pipeline(StandardScaler(), Ridge(alpha=10))
    log_counts = model.fit(x, np.log1p(y)).predict(test)
    return np.maximum(0, np.expm1(log_counts)) + 0.01


def controls(data, reference, detection):
    """Generate rules, five held-band fits and separate same-section fits."""
    g = data["guide"]
    a = data["area"]
    area_group = np.searchsorted(reference["threshold"], a, side="left")
    predictions = {
        "area": np.repeat(a[..., None], 4, axis=-1),
        "panel": np.repeat(g.sum(-1, keepdims=True) + 1, 4, axis=-1),
        "marker": 1 + np.stack([g[..., 0], g[..., 3] + g[..., 4],
                                g[..., 5], g[..., 1] + g[..., 2]], axis=-1),
    }
    x = features(data).reshape(-1, 9)
    y = data["truth"]
    if detection:
        name = "logistic"
        band = data["band"]
        table = reference["percent"] / 100
    else:
        name = "ridge"
        y = y.transpose(0, 2, 1).reshape(-1, 4)
        band = data["band"].repeat(4)
        table = reference["means"]
    blocked = np.full(y.shape, np.nan)
    for k in range(5):
        train = band != k
        blocked[~train] = fit_predict(x[train], y[train], x[~train], detection)
    predictions[name] = blocked
    predictions["ref_table"] = table[area_group]
    predictions[name + "_ref"] = fit_predict(
        features(reference), reference["truth"], x, detection)
    if detection:
        return predictions

    # Allocation arrays use bin, gene, cell order. Only now apply the known totals.
    return {"uniform": np.ones_like(data["truth"]),
            **{k: p.reshape(-1, 4, 4).transpose(0, 2, 1) for k, p in predictions.items()}}


def allocation(y, p):
    nonflat = np.ptp(y, axis=1) > 0
    nonempty = y.sum(1) > 0
    true_peak = y == y.max(1, keepdims=True)
    pred_peak = abs(p - p.max(1, keepdims=True)) < 1e-8
    left, right = np.triu_indices(4, 1)
    dy, dp = y[:, left] - y[:, right], p[:, left] - p[:, right]
    dp[abs(dp) < 1e-8] = 0
    credit = 0.5 + 0.5 * np.sign(dy) * np.sign(dp)
    e = y - y.mean(1, keepdims=True)
    f = p - p.mean(1, keepdims=True)
    return dict(
        skill=1 - ((y - p)**2).sum() / (e**2).sum(),
        top=(true_peak * fractions(pred_peak)).sum(1)[nonflat].mean(),
        direction=credit[dy != 0].mean(),
        corr=pearsonr(e.ravel(), f.ravel()).statistic if f.std() > 1e-10 else None,
        share_mae=abs(fractions(y[nonempty]) - fractions(p[nonempty])).mean(),
        true_mass=y.sum(), n_bin=len(y), nonflat=nonflat.sum(),
        nonzero=nonempty.sum(), contrast=(dy != 0).sum(),
    )


def detection_metrics(y, p, method):
    calibrated = method in {"P", "Q", "logistic", "logistic_ref", "ref_table"}
    return dict(auc=roc_auc_score(y, p), ap=average_precision_score(y, p),
                prevalence=y.mean(), n=len(y), positive=int(y.sum()),
                brier=np.mean((y - p)**2) if calibrated else None)


def score(data, reference, answers, detection):
    methods = controls(data, reference, detection)
    truth = data["truth"].astype(float)
    if detection:
        task = "T22"
        truth = (truth >= 1).astype(float)
        fields = ["auc", "ap", "prevalence", "brier"]
        methods.update({k: np.array(answers[k]) / 100 for k in "PQ" if k in answers})
    else:
        task = "T21C"
        fields = ["skill", "top", "direction", "corr", "share_mae"]
        methods.update({k: answers[k] for k in "AGH" if k in answers})
        methods = {k: fractions(w) * data["total"][..., None] for k, w in methods.items()}
    for name, p in methods.items():
        if p.shape != truth.shape or not np.isfinite(p).all():
            raise ValueError(f"Invalid {task} predictions for {name}")
        if not detection and not np.allclose(p.sum(-1), data["total"]):
            raise ValueError(f"Allocation changed a measured total for {name}")

    masks = {"all": np.ones(len(truth), bool), "common": data["common"],
             "new": ~data["common"], **{f"omit_{i}": data["band"] != i for i in range(5)}}
    genes, macro = [], []
    for group, include in masks.items():
        for method, pred in methods.items():
            rows = []
            for j, gene in enumerate(TARGETS):
                y, p = truth[include, j], pred[include, j]
                metrics = detection_metrics(y, p, method) if detection else allocation(y, p)
                rows.append(dict(group=group, method=method, gene=gene, **metrics))
            genes.extend(rows)
            means = {}
            for field in fields:
                values = [r[field] for r in rows]
                means[field] = None if None in values else np.mean(values)
            macro.append(dict(group=group, method=method, n=include.sum(), **means))
    return {task + "_summary": [r for r in macro if r["group"] == "all"],
            task + "_bands": macro, task + "_genes": genes}


def evaluate(data, answers):
    tables = score(data["grid"], data["reference"], answers, False)
    tables.update(score(data["cells"], data["reference"], answers, True))
    return tables
