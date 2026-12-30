"""Recompute paired endpoints from the released, de-identified contributions."""

from __future__ import annotations

from hashlib import sha256
from importlib.resources import files
import json
import math

_DATA = files("llm2bio").joinpath("data")


def catalog(*, edition: str = "paper") -> list[dict]:
    """Read a paper, handbook or selected-input catalog."""
    if edition == "selected":
        from .selected import selected_catalog

        return selected_catalog()
    rows = json.loads(_DATA.joinpath("results.json").read_text(encoding="utf-8"))
    if edition == "paper":
        return rows
    if edition != "handbook":
        raise ValueError(f"Unknown edition: {edition}")
    updates = json.loads(_DATA.joinpath("handbook.json").read_text(encoding="utf-8"))
    paper = {r["id"]: r for r in rows}
    if not paper.keys() <= updates.keys():
        raise ValueError("Handbook is missing a paper task")
    # Unchanged endpoints reuse the original evidence and checksum.
    return [
        {"id": key, **paper.get(key, {}), "evidence_file": key + ".json", **changes}
        for key, changes in updates.items()
    ]


def _aggregate(rule, values, target=None) -> float:
    if not values or not all(type(x) in (int, float) and math.isfinite(x) for x in values):
        raise ValueError("A score vector must contain finite numbers")
    if rule in ("mean", "rmse"):
        if rule == "rmse" and min(values) < 0:
            raise ValueError("Expected a non-negative mean squared error")
        mean = math.fsum(values) / len(values)
        return math.sqrt(mean) if rule == "rmse" else mean
    if target is None or len(values) != len(target):
        raise ValueError("Unpaired targets")
    if rule == "sse_reduction":
        if min(values) < 0 or not all(math.isfinite(x) and x >= 0 for x in target):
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
    raise ValueError(f"Unsupported aggregation {rule}")


def verify(key: str | None = None, *, edition: str = "paper") -> list[dict]:
    """Check file integrity, declared sample counts and both unrounded scores."""
    records = catalog(edition=edition)
    if len({r["id"] for r in records}) != len(records):
        raise ValueError("Repeated catalog IDs")
    out = []
    if edition == "selected":
        from .selected import verify_selected

        old_ids = {row["id"] for row in catalog(edition="handbook")}
        archive = {}
        if not key or key.lower() in old_ids:
            archive = {r["id"]: r for r in verify(key, edition="handbook")}
        for row in records:
            if not key or row["id"] == key.lower():
                out.append(verify_selected(row, archive.get(row["id"])))
        if not out:
            raise ValueError(f"No selected input for {key}")
        return out
    for row in records:
        code = row["id"]
        if key and code != key.lower():
            continue
        name = row.get("evidence_file", f"{code}.json")
        raw = _DATA.joinpath("evidence", name).read_bytes()
        if sha256(raw).hexdigest() != row["evidence_sha256"]:
            raise ValueError(f"{code} evidence checksum mismatch")
        case = json.loads(raw)
        if (code, row["aggregation"], row["unit"]) != (
            case["task"], case["aggregation"], case["unit"]
        ):
            raise ValueError(f"{code} metadata mismatch")
        result = {"id": code, "units": row["units"]}
        for method in ("model", "comparison"):
            if len(case[method]) != row["units"]:
                raise ValueError(f"{code} {method} count mismatch")
            value = _aggregate(row["aggregation"], case[method], case.get("target"))
            if not math.isclose(value, row[method], rel_tol=0, abs_tol=1e-10):
                raise ValueError(f"{code} {method} did not reproduce")
            result[method] = value
        out.append(result)
    if not out:
        raise ValueError(f"No published result for {key}")
    return out
