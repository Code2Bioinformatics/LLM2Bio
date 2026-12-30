"""Read the selected task inputs and replay their recorded comparisons.

Each group is reduced separately, then groups receive equal weight. For example,
the four osmFISH genes have equal weight even when molecule counts differ.
"""
from __future__ import annotations

from hashlib import sha256
from importlib.resources import files
import json
import math
from statistics import mean

DATA = files("llm2bio").joinpath("data")


def selected_catalog() -> list[dict]:
    """One selected input per task. Task numbers need not be consecutive."""
    return json.loads(DATA.joinpath("selected.json").read_text(encoding="utf-8"))


def reduce_group(rule: str, values: list, target: list | None = None) -> float:
    from .results import _aggregate

    if not values or not all(type(v) in (float, int) and math.isfinite(v) for v in values):
        raise ValueError("Invalid selected score vector")
    if rule == "mean":
        return _aggregate("mean", values)
    if target is None or len(values) != len(target) or not all(
        type(t) in (float, int) and math.isfinite(t) for t in target
    ):
        raise ValueError("Missing or invalid target values")
    if rule in ("kendall_b", "spearman", "sse_reduction"):
        return _aggregate(rule, values, target)
    if rule == "cosine":
        norm = math.hypot(*values) * math.hypot(*target)
        return math.fsum(x * y for x, y in zip(values, target)) / norm if norm else 0.0
    if rule == "mae":
        return mean(abs(x - y) for x, y in zip(values, target))
    if rule == "circular_mae":
        if not all(0 <= v <= 1 for v in values + target):
            raise ValueError("A cycle position must be within one turn")
        return mean(min(abs(x - y), 1 - abs(x - y)) for x, y in zip(values, target))
    if rule == "f1_binary":
        if not set(values + target) <= {0, 1}:
            raise ValueError("Binary labels required")
        denom = sum(values) + sum(target)
        return 2 * sum(x * y for x, y in zip(values, target)) / denom if denom else 0.0
    if rule in ("auroc", "balanced_accuracy"):
        if set(target) != {0, 1}:
            raise ValueError("Both reference classes are required")
        if rule == "auroc":
            from sklearn.metrics import roc_auc_score

            return float(roc_auc_score(target, values))
        if not set(values) <= {0, 1}:
            raise ValueError("Expected binary peak directions")
        return mean(mean(x == y for x, y in zip(values, target) if y == label)
                    for label in (0, 1))
    raise ValueError(f"Unknown selected metric {rule}")


def verify_selected(row: dict, archive: dict | None) -> dict:
    """Check selected scores. Unchanged paper or handbook evidence is reused."""
    code = row["id"]
    result = {"id": code, "units": row["units"]}
    if row["reuse_handbook"]:
        if archive is None:
            raise ValueError(f"{code} requires the handbook")
        result.update(archive)
    else:
        raw = DATA.joinpath("evidence", row["evidence_file"]).read_bytes()
        if sha256(raw).hexdigest() != row["evidence_sha256"]:
            raise ValueError(f"{code} selected evidence checksum mismatch")
        case = json.loads(raw)
        groups = case["groups"]
        if (case["task"], case["aggregation"], len(groups)) != (
            code, row["aggregation"], row["units"]
        ) or not groups:
            raise ValueError(f"{code} selected metadata mismatch")
        for side in ("model", "comparison"):
            if side == "comparison" and archive is not None:
                result[side] = archive[side]
                continue
            result[side] = mean(
                reduce_group(case["aggregation"], group[side], group.get("target"))
                for group in groups
            )
    for side in ("model", "comparison"):
        if not math.isclose(result[side], row[side], abs_tol=1e-10, rel_tol=0):
            raise ValueError(f"{code} selected {side} did not reproduce")
    return result
