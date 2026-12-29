"""Reference-based and marker-only estimators. No held-out labels are used."""
import itertools
import math

import numpy as np
from scipy.optimize import brentq, nnls
from scipy.special import xlogy
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler


def marker_matrix(groups):
    return (groups[:, None] == np.arange(4)).astype(np.int64)


def single_controls(x, groups, means, reference):
    """Use the training cells only for scaling and fitting the logistic classifier."""
    labels = np.repeat(np.arange(4), 512)
    scale = StandardScaler().fit(np.log1p(reference))
    # The original C=1 is equivalent to alpha=1 on versions that expose alpha.
    penalty = "alpha" if "alpha" in LogisticRegression().get_params() else "C"
    clf = LogisticRegression(max_iter=3000, **{penalty: 1.0})
    clf.fit(scale.transform(np.log1p(reference)), labels)
    modules = marker_matrix(groups)
    return dict(Detected=(x > 0).astype(np.int64) @ modules,
                UMI=x @ modules,
                Cosine=x @ (means / np.linalg.norm(means, axis=1, keepdims=True)).T,
                Logistic=clf.predict_proba(scale.transform(np.log1p(x))))


def gap(c, gradient):
    # Convexity bounds suboptimality by the gap to the best simplex vertex.
    return float(c @ (gradient - gradient.min()))


def constrained_ls(y, a, n):
    best, optimum = np.inf, None
    for size in range(1, 5):
        for *rest, last in itertools.combinations(range(4), size):
            c = np.zeros(4)
            if rest:
                c[rest] = np.linalg.lstsq(
                    (a[rest] - a[last]).T, y - n * a[last], rcond=None)[0]
            c[last] = n - c.sum()
            if c.min() < 0:
                continue
            value = np.sum((c @ a - y) ** 2)
            if value < best:
                best, optimum = value, c
    bound = gap(optimum, 2 * (a @ (optimum @ a - y)))
    if bound >= 1e-7:
        raise ArithmeticError("Least squares optimality check failed")
    return optimum, bound


def poisson(y, a, n):
    # Pairwise transfers on the simplex with exact line minimization.
    # Terms with zero observation contribute mu, including when mu == 0.
    pos = y > 0
    az, yz = a[:, pos], y[pos]
    sums = a.sum(axis=1)
    c = np.full(4, n / 4.0)
    for iteration in range(10000):
        mu = c @ az
        if np.any(mu <= 0):
            raise ArithmeticError("Zero rate for an observed count")
        grad = sums - az @ (yz / mu)
        bound = gap(c, grad)
        if bound < 1e-8:
            return c, bound, iteration
        i = int(np.argmin(grad))
        j = int(np.argmax(np.where(c > 0, grad, -np.inf)))
        if i == j:
            raise ArithmeticError("No descent direction")
        diff = az[i] - az[j]

        def slope(t):
            trial = c.copy()
            trial[i] += t
            trial[j] -= t
            rate = trial @ az
            if np.any(rate <= 0):
                return np.inf
            return sums[i] - sums[j] - diff @ (yz / rate)

        t = c[j] if slope(c[j]) <= 0 else brentq(
            slope, 0.0, c[j], xtol=1e-14, rtol=1e-14)
        c[i] += t
        c[j] -= t
    raise ArithmeticError("Poisson fit did not pass convex optimality check")


def grid(n):
    counts = np.array([(i, j, k, n-i-j-k)
                       for i in range(n+1) for j in range(n-i+1)
                       for k in range(n-i-j+1)])
    if len(counts) != math.comb(n + 3, 3):
        raise ArithmeticError("Incomplete integer simplex")
    return counts


def estimate(y, a, n, module, candidates, mu):
    raw = y @ module
    diag = np.diag(a @ module)
    ls, ls_gap = constrained_ls(y, a, n)
    pois, pois_gap, it = poisson(y, a, n)
    sq = np.sum((mu - y) ** 2, axis=1)
    neglog = np.sum(mu - xlogy(y, mu), axis=1)
    if (not np.isfinite(neglog.min()) or np.sum((ls @ a - y)**2) > sq.min() + 1e-7
            or np.sum(pois @ a - xlogy(y, pois @ a)) > neglog.min() + 1e-7):
        raise ArithmeticError("Continuous and integer solver checks disagree")
    pred = dict(Uniform=np.ones(4), UMI=raw, Mean_per_marker=raw / module.sum(0),
                NNLS=nnls(a.T, y)[0], Marker_calibrated=raw / diag,
                LS_n=ls, Poisson_n=pois, LS_integer=candidates[sq.argmin()],
                Poisson_integer=candidates[neglog.argmin()])
    info = dict(ls_gap=ls_gap, poisson_gap=pois_gap, transfers=it,
                grid_size=len(candidates), ls_minima=int((sq == sq.min()).sum()),
                poisson_minima=int((neglog == neglog.min()).sum()))
    return pred, info


def mix_controls(x, totals, groups, means):
    """Predict each mixture using only displayed totals, counts and rounded means."""
    modules = marker_matrix(groups)
    candidates = {}
    for n in (8, 20):
        numbers = grid(n)
        candidates[n] = (numbers, numbers @ means)
    results = {}
    checks = []
    for i, (y, n) in enumerate(zip(x, totals, strict=True)):
        pred, diagnostics = estimate(y, means, n, modules, *candidates[n])
        checks.append(dict(i=i, page=i//12+1, row=i%12+1, n=n, **diagnostics))
        for name, estimate_row in pred.items():
            if not np.isfinite(estimate_row).all() or np.any(estimate_row < 0):
                raise ArithmeticError(f"Invalid {name} prediction")
            if name.endswith(("_n", "_integer")) and abs(estimate_row.sum() - n) > 1e-8:
                raise ArithmeticError(f"{name} violated the mixture size constraint")
            results.setdefault(name, []).append(estimate_row)
    return {name: np.stack(rows) for name, rows in results.items()}, checks
