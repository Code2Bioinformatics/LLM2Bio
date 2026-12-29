"""T12. Score anonymous gene rankings and replay paired sensitivity analyses."""
from __future__ import annotations

import numpy as np
from scipy.stats import rankdata, spearmanr

from replay_io import integers, interval, multiplicities, records, require, validate_ranks

DRAWS = 2000
WIDTH = 96
CONTRASTS = (
    ("C", "P"), ("C", "D"), ("C", "cell_eta"), ("P", "partial"),
    ("D", "mean_rank"), ("cell_eta", "partial"), ("C", "page_C"),
    ("P", "page_P"), ("D", "page_D"), ("page_C", "page_P"),
    ("page_C", "cell_eta"), ("page_P", "partial"), ("page_D", "mean_rank"),
)


def experiment_ranks(filename, columns, n_blocks, seed):
    """Expand anonymous multiplicities into ranks for the exact recorded design.

    This is a lookup over a finite set of author-computed pooled effects.
    No individual profiles or experiment-specific measurements are required.
    """
    lookup = {}
    for row in records(filename):
        counts = tuple(integers(row["multiplicity"]))
        require(len(counts) == sum(counts) == n_blocks, "Invalid draw width")
        require(min(counts) >= 0 and max(counts) < n_blocks, "Invalid experiment selection")
        require(counts not in lookup, "Repeated lookup key")
        ranks = np.stack([integers(row[k]) for k in columns])
        require(ranks.shape == (len(columns), WIDTH), "Invalid replay dimensions")
        for vector in ranks:
            validate_ranks(vector, WIDTH)
        lookup[counts] = ranks
    draws = multiplicities(DRAWS, n_blocks, seed)
    require(set(lookup) == set(map(tuple, draws)), "Unmatched experiment draws")
    array = np.stack([lookup[tuple(row)] for row in draws])
    return array, lookup[(1,) * n_blocks]


def unit_ranks(values):
    """Center midranks and normalize them for a row-wise Spearman correlation."""
    ranks = rankdata(values, axis=-1).astype(float)
    ranks -= ranks.mean(axis=-1, keepdims=True)
    norm = np.linalg.norm(ranks, axis=-1, keepdims=True)
    require(np.all(norm > 0), "An ordering is constant")
    return ranks / norm


def rho(a, b):
    # Unit vectors can have a floating-point dot product just above 1.
    return np.clip((unit_ranks(a) * unit_ranks(b)).sum(axis=-1), -1.0, 1.0)


def top_weights(x, count):
    threshold = np.sort(x)[-count]
    tied = x == threshold
    selected = x > threshold
    return selected.astype(float) + tied * ((count - selected.sum()) / tied.sum())


def gene_samples(strata):
    """Reproduce the study's interleaved permutation and bootstrap random stream."""
    rng = np.random.default_rng(300116)
    permutations = np.zeros((5000, WIDTH), dtype=int)
    samples = []
    for k in range(1, 5):
        idx = np.flatnonzero(strata == k)
        require(len(idx) == 24, "Expected four equal abundance strata")
        permutations[:, idx] = rng.permuted(np.tile(idx, (5000, 1)), axis=1)
        samples.append(rng.choice(idx, size=(3000, len(idx)), replace=True))
    return np.column_stack(samples), permutations


def matched_order(values, target, abundance):
    """Compare genes with similar discovery abundance in groups of eight and pairs."""
    order = np.argsort(abundance, kind="stable")

    def local_ranks(v):
        u = rankdata(v[order].reshape(-1, 8), axis=1)
        return (u - u.mean(axis=1, keepdims=True)).ravel()

    left, right = order.reshape(-1, 2).T
    signs = np.sign(values[left] - values[right]) * np.sign(target[left] - target[right])
    return dict(
        local_rank_corr=np.corrcoef(local_ranks(values), local_ranks(target))[0, 1],
        pair_accuracy=0.5 + 0.5 * signs.mean(), pair_correct=(signs > 0).sum(),
        pair_tied=(signs == 0).sum(), pair_reversed=(signs < 0).sum(),
    )


def panel_data(rows, panel):
    selected = [r for r in rows if int(r["panel"]) == panel]
    require(len(selected) == WIDTH, "Incomplete panel")
    columns = {
        key: np.array([int(row[key]) for row in selected])
        for key in selected[0] if key != "panel"
    }
    strata = columns.pop("stratum")
    for ranks in columns.values():
        validate_ranks(ranks, WIDTH)
    target = columns.pop("target")
    validation_cell = columns.pop("validation_cell")
    for name, c, p in (
        ("mean_rank", "cell_eta", "partial"), ("page_D", "page_C", "page_P")
    ):
        columns[name] = (rankdata(columns[c]) + rankdata(columns[p])) / 2
    return columns, target, validation_cell, strata


def additive_gain(scores):
    return (scores["C"] - scores["P"]) - (scores["page_C"] - scores["page_P"])


def score():
    panels = records("panel_ranks.csv")
    require(len(panels) == 2 * WIDTH, "Expected two panels")
    validation, full_target = experiment_ranks(
        "validation_ranks.csv", ["panel_1", "panel_2"], 8, 66173,
    )
    discovery, full_discovery = experiment_ranks(
        "discovery_ranks.csv", ["cell_1", "pooled_1", "cell_2", "pooled_2"], 7, 204516,
    )

    results, differences, gains, sensitivity = [], [], [], []
    for panel in (1, 2):
        scores, target, cell, strata = panel_data(panels, panel)
        j = panel - 1
        np.testing.assert_array_equal(full_target[j], target)
        np.testing.assert_array_equal(full_discovery[2 * j], scores["cell_eta"])
        np.testing.assert_array_equal(full_discovery[2 * j + 1], scores["partial"])
        gene_ix, perm_ix = gene_samples(strata)
        gene_target = unit_ranks(target[gene_ix])
        perm_target = unit_ranks(target)[perm_ix]
        held = unit_ranks(validation[:, j])
        sample_rho, block_rho, point, overlap = {}, {}, {}, {}

        for name, v in scores.items():
            u = unit_ranks(v)
            point[name] = float(u @ unit_ranks(target))
            np.testing.assert_allclose(
                point[name], spearmanr(v, target).statistic, rtol=0, atol=1e-13,
            )
            sample_rho[name] = (unit_ranks(v[gene_ix]) * gene_target).sum(axis=1)
            block_rho[name] = (held * u).sum(axis=1)
            null = (perm_target * u).sum(axis=1)
            low, high = interval(sample_rho[name])
            block_low, block_high = interval(block_rho[name])
            overlap[name] = {
                f"top{k}": top_weights(v, k) @ top_weights(target, k)
                for k in (10, 20)
            }
            results.append(dict(
                panel=panel, method=name, rho=point[name], **overlap[name],
                gene_low=low, gene_high=high, validation_low=block_low,
                validation_high=block_high, rho_validation_cell=rho(v, cell),
                permuted_mean=null.mean(),
                permutation_p=(1 + np.sum(null >= point[name] - 1e-12)) / (len(null) + 1),
                **matched_order(v, target, scores["abundance"]),
            ))

        for left, right in CONTRASTS:
            x, y = scores[left], scores[right]
            gl, gh = interval(sample_rho[left] - sample_rho[right])
            bl, bh = interval(block_rho[left] - block_rho[right])
            differences.append(dict(
                panel=panel, left=left, right=right,
                delta=point[left] - point[right], gene_low=gl, gene_high=gh,
                validation_low=bl, validation_high=bh, prediction_rho=rho(x, y),
                different_ranks=np.sum(rankdata(x) != rankdata(y)),
                delta_top10=overlap[left]["top10"] - overlap[right]["top10"],
                delta_top20=overlap[left]["top20"] - overlap[right]["top20"],
            ))

        gl, gh = interval(additive_gain(sample_rho))
        bl, bh = interval(additive_gain(block_rho))
        gains.append(dict(
            panel=panel, model_gain=point["C"] - point["P"],
            direct_gain=point["page_C"] - point["page_P"],
            model_minus_direct=additive_gain(point), gene_low=gl, gene_high=gh,
            validation_low=bl, validation_high=bh,
        ))

        # Only arithmetic statistics were refit on the resampled discovery side.
        c, p = discovery[:, 2 * j], discovery[:, 2 * j + 1]
        for label, reference in (("discovery", target), ("both", validation[:, j])):
            rc, rp = rho(c, reference), rho(p, reference)
            delta = rc - rp
            low, high = interval(delta)
            sensitivity.append(dict(
                panel=panel, resampled=label, draws=len(delta),
                observed=point["cell_eta"] - point["partial"],
                median_cell=np.median(rc), median_pooled=np.median(rp),
                median_delta=np.median(delta), low=low, high=high, positive=(delta > 0).sum(),
            ))

    return {
        "panel_scores": results, "panel_deltas": differences,
        "panel_input_gains": gains, "panel_resampling": sensitivity,
    }

