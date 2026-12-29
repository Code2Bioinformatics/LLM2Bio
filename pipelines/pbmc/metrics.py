"""Single-cell scoring, mixture errors and paired, stratified bootstrap intervals."""
from itertools import combinations

import numpy as np
from sklearn.metrics import confusion_matrix, f1_score

from rebuild import CODES as C


TOL = 1e-8
NREP = 5000
BOOTSTRAP_SEED = 230662


def score_singles(scores, truth, x):
    """Break score ties in B, M, T, N order and always evaluate four labels."""
    cases, summary, confusion, paired = [], [], [], {}
    total = x.sum(1)
    detected = (x > 0).sum(1)
    subsets = {"all": np.ones(len(x), bool), "null": total == 0,
               "positive": total > 0, "1-3": (total > 0) & (total < 4), "4+": total >= 4}
    for method, matrix in scores.items():
        pred = matrix.argmax(1)
        tied = (matrix == matrix.max(1, keepdims=True)).sum(1) > 1
        paired[method] = pred
        for i, label in enumerate(pred):
            cases.append(dict(i=i, method=method, reference=C[truth[i]], pred=C[label],
                              panel=total[i], detected=detected[i], tied=int(tied[i])))
        cm = confusion_matrix(truth, pred, labels=np.arange(4))
        for j, row in enumerate(cm):
            confusion.append(dict(method=method, source=C[j], **dict(zip(C, row))))
        for name, mask in subsets.items():
            if not mask.any():
                continue
            hit = pred[mask] == truth[mask]
            f1 = f1_score(truth[mask], pred[mask], labels=np.arange(4),
                          average="macro", zero_division=0)
            summary.append(dict(method=method, subset=name, n=mask.sum(), ties=tied[mask].sum(),
                                correct=hit.sum(), accuracy=hit.mean(), macro_f1=f1))
    output = {"S_summary": summary, "S_cases": cases, "S_confusion": confusion}
    if "S" in paired:
        pred = paired.pop("S")
        good = pred == truth
        pairs = []
        for method, other in paired.items():
            hit = other == truth
            pairs.append(dict(comparison="S-" + method, disagree=(pred != other).sum(),
                              gain=(good & ~hit).sum(), loss=(~good & hit).sum(),
                              both_right=(good & hit).sum(), both_wrong=(~good & ~hit).sum()))
        output["S_pairs"] = pairs
    return output


def make_subsets(n, alpha):
    groups = {"all": np.arange(len(n))}
    strata = []
    for size in (8, 20):
        groups[f"n={size}"] = np.flatnonzero(n == size)
        for level in (0.5, 3):
            ids = np.flatnonzero((n == size) & (alpha == level))
            if len(ids) != 30:
                raise ValueError("Unexpected mixture stratum size")
            groups[f"n={size}_alpha={level}"] = ids
            strata.append(ids)
    for level in (0.5, 3):
        groups[f"alpha={level}"] = np.flatnonzero(alpha == level)
    for page in range(10):
        groups[f"page={page+1:02}"] = np.arange(12*page, 12*page+12)
    return groups, strata


def fieldmap(prefix, v):
    return {prefix + c: x for c, x in zip(C, v, strict=True)}


def score_mixtures(raw, count, n, alpha):
    """Share all bootstrap indices across methods and preserve each of the four strata."""
    truth = count / n[:, None]
    groups, strata = make_subsets(n, alpha)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    index = np.concatenate(
        [rng.choice(g, size=(NREP, len(g)), replace=True) for g in strata], axis=1)
    out, summary, dist, values, boot, per_point = [], [], [], {}, {}, {}
    for method, v in raw.items():
        v = np.asarray(v, dtype=float)
        s = v.sum(1)
        p = np.divide(v, s[:, None], out=np.full_like(v, 0.25), where=s[:, None] > 0)
        if not np.allclose(p.sum(1), 1.0, atol=1e-12, rtol=0):
            raise ValueError("Non-normalizable mixture prediction")
        e = p - truth
        mse = (e**2).mean(1)
        mae = np.abs(e).mean(1)
        maxset = p == p.max(1, keepdims=True)
        dom = (maxset & (truth == truth.max(1, keepdims=True))).sum(1) / maxset.sum(1)
        grid = p * n[:, None]
        lattice = np.max(abs(grid - np.rint(grid)), axis=1) <= TOL
        exact = np.max(abs(grid - count), axis=1) <= TOL
        raw_integer = (np.max(abs(v - np.rint(v)), axis=1) <= TOL) & (abs(s - n) <= TOL)
        if not np.all(~exact | lattice) or not np.all(~raw_integer | lattice):
            raise ArithmeticError("Integer count check failed")
        for i, (t, pred) in enumerate(zip(truth, p)):
            out.append(dict(i=i, page=i//12+1, row=i%12+1, method=method, n=n[i],
                            conc=alpha[i], **fieldmap("true_count_", count[i]),
                            **fieldmap("true_", t), **fieldmap("raw_", v[i]),
                            raw_sum=s[i], zero_output=int(s[i] == 0),
                            **fieldmap("est_", pred), **fieldmap("est_count_", grid[i]),
                            raw_integer_n=int(raw_integer[i]), integer_n=int(lattice[i]),
                            exact_counts=int(exact[i]), MAE=mae[i], MSE=mse[i],
                            TV=2*mae[i], dominant=dom[i]))
        for subset, ids in groups.items():
            cor = {"r_" + c: (np.corrcoef(truth[ids, j], p[ids, j])[0, 1]
                              if np.ptp(p[ids, j]) and np.ptp(truth[ids, j]) else "")
                   for j, c in enumerate(C)}
            summary.append(dict(method=method, subset=subset, n=len(ids),
                                zero_output=int((s[ids] == 0).sum()),
                                rmse=np.sqrt(mse[ids].mean()), mae=mae[ids].mean(),
                                TV=2*mae[ids].mean(), dominant=dom[ids].mean(),
                                ties=int((maxset[ids].sum(1) > 1).sum()), **cor,
                                raw_integer_n=int(raw_integer[ids].sum()),
                                integer_n=int(lattice[ids].sum()), exact_counts=int(exact[ids].sum()),
                                max_abs_err=abs(e[ids]).max()))
            if subset.startswith("page"):
                continue
            for j, c in enumerate(C):
                t, q = truth[ids, j], p[ids, j]
                dist.append(dict(method=method, subset=subset, source=c, n=len(ids),
                                 true_mean=t.mean(), pred_mean=q.mean(), bias=(q-t).mean(),
                                 true_sd=t.std(), pred_sd=q.std(),
                                 p05=np.quantile(q, .05), p50=np.median(q), p95=np.quantile(q, .95),
                                 true_zero=int((t == 0).sum()), pred_zero=int((q <= TOL).sum()),
                                 missed=int(((q <= TOL) & (t > 0)).sum()),
                                 false_presence=int(((q > TOL) & (t == 0)).sum()),
                                 exact_count=int((abs(q-t)*n[ids] <= TOL).sum()),
                                 rmse=np.sqrt(np.mean((q-t)**2))))
        values[method] = np.sqrt(mse.mean())
        per_point[method] = mse
        boot[method] = np.sqrt(mse[index].mean(axis=1))
    comparisons = []
    for a, b in combinations(raw, 2):
        lower, upper = np.quantile(boot[a] - boot[b], [.025, .975])
        diff = per_point[a] - per_point[b]
        comparisons.append(dict(comparison=f"{a}-{b}", first=a, second=b,
                                delta=values[a]-values[b], lo=lower, hi=upper,
                                n_resamples=NREP, better=int((diff < -1e-12).sum()),
                                tied=int((np.abs(diff) <= 1e-12).sum()),
                                worse=int((diff > 1e-12).sum())))
    return {"mix_cases": out, "mix_summary": summary, "mix_distribution": dist,
            "mix_delta": comparisons}
