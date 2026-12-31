"""T02. Compare collection-day orderings with paired experiment resampling."""
from __future__ import annotations

from itertools import combinations

import numpy as np
from scipy.stats import kendalltau, spearmanr

from .replay_io import (
    integers, interval, multiplicities, records, require, task_summary, validate_ranks,
)

EXPERIMENTS = "ABCDEFGH"
DAYS = range(4)
MAIN = "marker_day_references"
MODULES = "smoothed_module_table"
BARS = "marker_bars_16"
HEATMAPS = "marker_heatmaps"
PAIRED_BARS = "paired_module_bars"
DISPLAYS = {
    MAIN: "summary", MODULES: "control", PAIRED_BARS: "representation",
    HEATMAPS: "extension", BARS: "control",
}
BASELINES = ("HVG_PC1", "stage_3", "stage_3_sm", "stage_4", "stage_4_sm",
             "page_mean", "page_mean_int")
METHODS = (*DISPLAYS, *BASELINES)
SMOOTHING = (
    ("stage_3_sm", "stage_3"),
    ("stage_4_sm", "stage_4"),
    ("stage_4_sm", "stage_3"),
)


def load_orders(replication=False):
    """Each list is sorted independently. Sorted positions do not identify cells."""
    methods = (HEATMAPS, MODULES) if replication else METHODS
    groups = {}
    for row in records("time_replication.csv" if replication else "time_orders.csv"):
        key = row["experiment"], int(row["day"]), row["method"]
        ranks = integers(row["ordered_ranks"])
        require(key not in groups and np.all(np.diff(ranks) >= 0), "Invalid rank list")
        groups[key] = ranks
    require(len(groups) == len(EXPERIMENTS) * len(DAYS) * len(methods), "Missing groups")

    days, blocks = [], []
    values = {method: [] for method in methods}
    for block, name in enumerate(EXPERIMENTS):
        for day in DAYS:
            size = len(groups[name, day, MODULES])
            if not replication:
                require(size == len(groups[name, 0, MODULES]), "Unbalanced experiment")
            for method in methods:
                ranks = groups[name, day, method]
                require(len(ranks) == size > 0, "Experiment counts disagree")
                values[method].extend(ranks)
            days.extend([day] * size)
            blocks.extend([block] * size)
    values = {key: np.asarray(v) for key, v in values.items()}
    expected = [48, 54, 44, 46] if replication else [96] * 4
    require(np.bincount(days).tolist() == expected, "Unexpected day counts")
    for ranks in values.values():
        validate_ranks(ranks, sum(expected))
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


def score_sample(replication):
    day, block, estimates = load_orders(replication)
    n = len(day)
    total = n * (n - 1) // 2
    k = len(EXPERIMENTS)
    # Keep the study's two resampling designs separate. The display comparisons
    # use 2,000 draws and the marker-panel and smoothing controls use 5,000.
    displays = multiplicities(2000, k, 855531)
    weights = displays if replication else np.vstack([displays, multiplicities(5000, k, 396453)])
    display_draws = slice(0, len(displays))
    control_draws = slice(len(displays), None)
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

        display = replication or name in (MAIN, HEATMAPS, PAIRED_BARS)
        sample = draws[name][display_draws if display else control_draws]
        lo, hi = interval(sample)
        immediate = [row["accuracy"] for row in all_days if row["adjacent"]]
        metrics.append(dict(
            method=name, n=n, role="replication" if replication else DISPLAYS.get(name, "baseline"),
            tau=tau, rho=spearmanr(day, v).statistic, draws=len(sample),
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

    comparisons = [(HEATMAPS, MODULES, display_draws)]
    if not replication:
        comparisons.extend((MAIN, name, display_draws) for name in METHODS if name != MAIN)
        comparisons.extend([(PAIRED_BARS, MODULES, display_draws),
                            (HEATMAPS, PAIRED_BARS, display_draws),
                            (MODULES, BARS, control_draws)])
        comparisons.extend((method, name, control_draws)
                           for method in (MODULES, BARS) for name in BASELINES)
    for left, right, draw_range in comparisons:
        diff = within[left] - within[right]
        leave = omitted[left] - omitted[right]
        difference = (draws[left] - draws[right])[draw_range]
        lo, hi = interval(difference)
        changes.append(dict(
            left=left, right=right, delta=by_method[left] - by_method[right], draws=len(difference),
            low=lo, high=hi, within_mean=diff.mean(), within_median=np.median(diff),
            within_min=diff.min(), within_max=diff.max(), wins=(diff > 1e-12).sum(),
            ties=(abs(diff) <= 1e-12).sum(), losses=(diff < -1e-12).sum(),
            omit_min=leave.min(), omit_max=leave.max(),
        ))

    for left, right in (() if replication else SMOOTHING):
        model_gain = by_method[MODULES] - by_method[BARS]
        model_draws = (draws[MODULES] - draws[BARS])[control_draws]
        direct = by_method[left] - by_method[right]
        change = (draws[left] - draws[right])[control_draws]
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
            diff = adjacent[MODULES][:, day0] - u[:, day0]
            scores = u[:, day0]
            adjacent_rows.append(dict(
                method=name, earlier=day0, later=day0 + 1, experiment_mean=scores.mean(),
                minimum=scores.min(), maximum=scores.max(), below_half=(scores < 0.5).sum(),
                module_delta_mean=diff.mean(), module_wins=(diff > 1e-12).sum(),
                tied=(abs(diff) <= 1e-12).sum(), module_losses=(diff < -1e-12).sum(),
            ))

    credits = []
    contrasts = [(HEATMAPS, MODULES)] if replication else [(MAIN, MODULES), (MODULES, BARS)]
    for left, right in contrasts:
        for a, b in zip(pooled[left], pooled[right], strict=True):
            points = a["correct"] - b["correct"] + (a["tied"] - b["tied"]) / 2
            credits.append(dict(
                left=left, right=right, earlier=a["earlier"], later=a["later"],
                n_pairs=a["n_pairs"], left_accuracy=a["accuracy"],
                right_accuracy=b["accuracy"], net_pair_points=points,
            ))
    tables = {
        "time_scores": metrics, "time_deltas": changes,
        "time_blocks": block_rows, "time_day_pairs": pairs,
        "time_adjacent": adjacent_rows, "time_pair_gains": credits,
    }
    for rows in tables.values():
        for row in rows:
            row["n"] = n
    if not replication:
        tables["time_preprocessing"] = gains
        tables["summary"] = [task_summary(
            "t02", MAIN, day, estimates[MAIN], estimates["HVG_PC1"], kendalltau,
        )]
        tables["representations"] = [
            dict(task="T02", condition=r["method"], role=r["role"], readings=1, score=r["tau"])
            for r in metrics if r["method"] in DISPLAYS
        ]
    return tables


def score():
    tables = score_sample(replication=False)
    for name, rows in score_sample(replication=True).items():
        tables[name].extend(rows)
    return tables

