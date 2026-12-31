"""Reduce a vector of saved contributions or predictions to a single score."""

from __future__ import annotations

import math
from statistics import mean


def _finite(values: list) -> bool:
    return all(type(x) in (float, int) and math.isfinite(x) for x in values)


def reduce_group(rule: str, values: list, target: list | None = None) -> float:
    """Apply one metric before averaging across independently scored groups.

    The RMSE inputs are squared errors, and the SSE reduction inputs are
    squared errors paired with those of a reference predictor. All other
    target-based metrics take predictions paired with observations.
    """
    if not values or not _finite(values):
        raise ValueError("A score vector must contain finite numbers")
    if rule in ("mean", "rmse"):
        if rule == "rmse" and min(values) < 0:
            raise ValueError("Expected non-negative squared errors")
        average = math.fsum(values) / len(values)
        return math.sqrt(average) if rule == "rmse" else average
    if target is None or len(values) != len(target) or not _finite(target):
        raise ValueError("Missing or invalid target values")
    pairs = zip(values, target, strict=True)
    if rule == "sse_reduction":
        if min(values) < 0 or min(target) < 0:
            raise ValueError("Expected non-negative squared errors")
        denominator = math.fsum(target)
        if not denominator:
            raise ValueError("The reference error must be positive")
        return 1.0 - math.fsum(values) / denominator
    if rule == "macro_f1":
        from sklearn.metrics import f1_score

        return float(f1_score(target, values, average="macro", zero_division=0))
    if rule in ("kendall_b", "spearman"):
        from scipy.stats import kendalltau, spearmanr

        fn = kendalltau if rule == "kendall_b" else spearmanr
        return float(fn(target, values).statistic)
    if rule == "cosine":
        norm = math.hypot(*values) * math.hypot(*target)
        return math.fsum(x * y for x, y in pairs) / norm if norm else 0.0
    if rule == "mae":
        return mean(abs(x - y) for x, y in pairs)
    if rule == "circular_mae":
        if not all(0 <= v <= 1 for v in values + target):
            raise ValueError("A cycle position must be within one turn")
        return mean(min(abs(x - y), 1 - abs(x - y)) for x, y in pairs)
    if rule == "f1_binary":
        if not set(values + target) <= {0, 1}:
            raise ValueError("Binary labels required")
        denominator = sum(values) + sum(target)
        return 2 * sum(x * y for x, y in pairs) / denominator if denominator else 0.0
    if rule in ("auroc", "balanced_accuracy"):
        if set(target) != {0, 1}:
            raise ValueError("Both reference classes are required")
        if rule == "auroc":
            from sklearn.metrics import roc_auc_score

            return float(roc_auc_score(target, values))
        if not set(values) <= {0, 1}:
            raise ValueError("Binary labels required")
        return mean(mean(x == y for x, y in zip(values, target, strict=True) if y == label)
                    for label in (0, 1))
    raise ValueError(f"Unsupported aggregation {rule}")
