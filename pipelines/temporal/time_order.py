"""T02. Compare collection-day orderings with paired experiment resampling."""
from __future__ import annotations

from itertools import combinations

import numpy as np
from scipy.stats import kendalltau, spearmanr

from replay_io import integers, interval, multiplicities, records, require, validate_ranks

EXPERIMENTS = "ABCDEFGH"
DAYS = range(4)
METHODS = (
    "C00", "C07", "HVG_PC1", "legacy_stage", "legacy_stage_sm",
    "wide_stage", "wide_stage_sm", "page_Avg", "page_Avg_int",
)
SMOOTHING = (
    ("legacy_stage_sm", "legacy_stage"),
    ("wide_stage_sm", "wide_stage"),
    ("wide_stage_sm", "legacy_stage"),
)


def load_orders():
    """Each list is sorted independently. Sorted positions do not identify cells."""
    groups = {}
    for row in records("time_orders.csv"):
        key = row["experiment"], int(row["day"]), row["method"]
        ranks = integers(row["ordered_ranks"])
        require(key not in groups and np.all(np.diff(ranks) >= 0), "Invalid rank list")
        groups[key] = ranks
    require(len(groups) == len(EXPERIMENTS) * len(DAYS) * len(METHODS), "Missing groups")

    days, blocks = [], []
    values = {method: [] for method in METHODS}
    for block, name in enumerate(EXPERIMENTS):
        size = len(groups[name, 0, "C00"])
        for day in DAYS:
            for method in METHODS:
                ranks = groups[name, day, method]
                require(len(ranks) == size > 0, "Experiment counts disagree")
                values[method].extend(ranks)
            days.extend([day] * size)
            blocks.extend([block] * size)
    values = {key: np.asarray(v) for key, v in values.items()}
    for ranks in values.values():
        validate_ranks(ranks, 384)
    return np.asarray(days), np.asarray(blocks), values


def day_pairs(day, vector, method, scope):
    """Enumerate later-minus-earlier predictions, scoring ties as half a point."""
    result = []
    for a, b in combinations(DAYS, 2):
        delta = vector[day == b, None] - vector[None, day == a]
        right = int(np.sum(delta > 0))
        reversed_count = int(np.sum(delta < 0))
        ties = int(np.sum(delta == 0))
        result.append(dict(
            scope=scope, method=method, earlier=a, later=b, adjacent=int(b == a + 1),
            n_pairs=delta.size, correct=right, reversed=reversed_count, tied=ties,
            accuracy=(right + ties / 2) / delta.size,
        ))
    return result


def tau_kernel(day, score, block):
    """Store pair sums per ordered pair of experiments for a weighted tau-b."""
    size = len(EXPERIMENTS)
    cross = (size * block[:, None] + block[None, :]).ravel()
    order = np.sign(day[:, None] - day[None, :])
    sign = np.sign(score[:, None] - score[None, :])

    def kernel(values):
        return np.bincount(cross, weights=values.ravel(), minlength=size**2).reshape(size, size)

    numer = kernel(order * sign)
    time_denom = kernel(abs(order))
    rank_denom = kernel(abs(sign))

    def evaluate(weights):
        # The same multiplicities enter both axes, including repeated blocks.
        def quadratic(matrix):
            return np.sum((weights @ matrix) * weights, axis=1)

        return quadratic(numer) / np.sqrt(quadratic(time_denom) * quadratic(rank_denom))

    return evaluate


def score():
    day, block, estimates = load_orders()
    n = len(day)
    total = n * (n - 1) // 2
    k = len(EXPERIMENTS)
    weights = multiplicities(5000, k, 396453)
    unit = np.eye(k, dtype=int)
    by_method, draws, within, omitted = {}, {}, {}, {}
    metrics, pairs, block_rows, changes, gains = [], [], [], [], []
    pooled, adjacent = {}, {}

    for name, v in estimates.items():
        all_days = day_pairs(day, v, name, "pooled")
        pairs.extend(all_days)
        pooled[name] = all_days
        right, wrong, tied = (
            sum(row[field] for row in all_days) for field in ("correct", "reversed", "tied")
        )
        cross = right + wrong + tied
        sizes = np.bincount(v)
        score_ties = int((sizes * (sizes - 1)).sum() // 2)
        tau = (right - wrong) / np.sqrt(cross * (total - score_ties))
        np.testing.assert_allclose(
            tau, kendalltau(day, v, variant="b").statistic, rtol=0, atol=1e-13,
        )
        by_method[name] = tau
        evaluate = tau_kernel(day, v, block)
        draws[name] = evaluate(weights)
        within[name] = evaluate(unit)
        omitted[name] = evaluate(1 - unit)
        for j in (0, 1, len(weights) - 1):
            ix = np.repeat(np.arange(n), weights[j, block])
            check = kendalltau(day[ix], v[ix], variant="b").statistic
            np.testing.assert_allclose(draws[name][j], check, rtol=0, atol=1e-13)

        lo, hi = interval(draws[name])
        immediate = [row["accuracy"] for row in all_days if row["adjacent"]]
        metrics.append(dict(
            method=name, n=n, tau=tau, rho=spearmanr(day, v).statistic,
            low=lo, high=hi, cross_pairs=cross, correct=right, reversed=wrong,
            cross_ties=tied, same_day_ties=score_ties - tied,
            distinct_scores=len(np.unique(v)), pair_accuracy=(right + tied / 2) / cross,
            adjacent_mean=np.mean(immediate), last_adjacent=immediate[-1],
            fixed_denominator=(right - wrong) / np.sqrt(cross * total),
        ))
        adjacent[name] = []
        for b, label in enumerate(EXPERIMENTS):
            keep = block == b
            rows = day_pairs(day[keep], v[keep], name, label)
            pairs.extend(rows)
            adjacent[name].append([row["accuracy"] for row in rows if row["adjacent"]])
            for mask, expected in ((keep, within[name][b]), (~keep, omitted[name][b])):
                observed = kendalltau(day[mask], v[mask], variant="b").statistic
                np.testing.assert_allclose(observed, expected, rtol=0, atol=1e-13)
            block_rows.append(dict(
                method=name, experiment=label, cells=keep.sum(),
                within_tau=within[name][b], omit_tau=omitted[name][b],
            ))
        adjacent[name] = np.asarray(adjacent[name])

    comparisons = [("C07", name) for name in METHODS if name != "C07"]
    comparisons += [("C00", name) for name in METHODS if name not in ("C00", "C07")]
    for left, right in comparisons:
        diff = within[left] - within[right]
        leave = omitted[left] - omitted[right]
        lo, hi = interval(draws[left] - draws[right])
        changes.append(dict(
            left=left, right=right, delta=by_method[left] - by_method[right],
            low=lo, high=hi, within_mean=diff.mean(), within_median=np.median(diff),
            within_min=diff.min(), within_max=diff.max(), wins=(diff > 1e-12).sum(),
            ties=(abs(diff) <= 1e-12).sum(), losses=(diff < -1e-12).sum(),
            omit_min=leave.min(), omit_max=leave.max(),
        ))

    model_gain = by_method["C07"] - by_method["C00"]
    model_draws = draws["C07"] - draws["C00"]
    for left, right in SMOOTHING:
        direct = by_method[left] - by_method[right]
        change = draws[left] - draws[right]
        lo, hi = interval(change)
        net_lo, net_hi = interval(model_draws - change)
        gains.append(dict(
            left=left, right=right, direct_gain=direct, direct_low=lo, direct_high=hi,
            model_gain=model_gain, model_minus_direct=model_gain - direct,
            net_low=net_lo, net_high=net_hi,
        ))

    adjacent_rows = []
    for name, u in adjacent.items():
        for day0 in range(3):
            diff = adjacent["C07"][:, day0] - u[:, day0]
            scores = u[:, day0]
            adjacent_rows.append(dict(
                method=name, earlier=day0, later=day0 + 1, experiment_mean=scores.mean(),
                minimum=scores.min(), maximum=scores.max(), below_half=(scores < 0.5).sum(),
                c07_delta_mean=diff.mean(), c07_wins=(diff > 1e-12).sum(),
                tied=(abs(diff) <= 1e-12).sum(), c07_losses=(diff < -1e-12).sum(),
            ))

    revision = []
    for current, prior in zip(pooled["C07"], pooled["C00"], strict=True):
        points = current["correct"] - prior["correct"] + (current["tied"] - prior["tied"]) / 2
        revision.append(dict(
            earlier=current["earlier"], later=current["later"], n_pairs=current["n_pairs"],
            C00=prior["accuracy"], C07=current["accuracy"], net_pair_points=points,
        ))
    return {
        "time_scores": metrics, "time_deltas": changes, "time_preprocessing": gains,
        "time_blocks": block_rows, "time_day_pairs": pairs,
        "time_adjacent": adjacent_rows, "time_revision": revision,
    }

