"""Read task inputs and recompute paired scores from their evidence.

Each group is reduced separately, then groups receive equal weight. For example,
the four osmFISH genes have equal weight even when molecule counts differ.
"""
from __future__ import annotations

from hashlib import sha256
from importlib.resources import files
import json
import math
from statistics import mean

from .metrics import reduce_group

DATA = files("llm2bio").joinpath("data")


def canonical_id(key: str) -> str:
    """Use the public task number, accepting the source ID of the ion study."""
    key = key.lower()
    return "t38" if key == "t39" else key


def selected_catalog() -> list[dict]:
    """Read the input descriptions and check their links to recorded task IDs."""
    rows = json.loads(DATA.joinpath("selected.json").read_text(encoding="utf-8"))
    ids = {r["id"] for r in rows}
    if not rows or len(ids) != len(rows):
        raise ValueError("Empty catalog or repeated task IDs")
    for row in rows:
        if row["id"] != canonical_id(row["evidence_id"]):
            raise ValueError(f"{row['id']} task ID differs from its evidence ID")
    return rows


def _read_evidence(row, prefix):
    """Check the bytes and source identity before aggregating either side."""
    raw = DATA.joinpath("evidence", row[prefix + "_file"]).read_bytes()
    if sha256(raw).hexdigest() != row[prefix + "_sha256"]:
        raise ValueError(f"{row['id']} {prefix} checksum mismatch")
    case = json.loads(raw)
    if case["task"] != row["evidence_id"]:
        raise ValueError(f"{row['id']} {prefix} task mismatch")
    return case


def _flat_score(row, case, side, prefix=""):
    if (case["aggregation"], case["unit"], len(case[side])) != (
        row[prefix + "aggregation"], row[prefix + "unit"], row[prefix + "units"]
    ):
        raise ValueError(f"{row['id']} {side} metadata mismatch")
    return reduce_group(case["aggregation"], case[side], case.get("target"))


def verify_selected(row: dict) -> dict:
    """Recompute a task from shared evidence or from two independent records."""
    code = row["id"]
    result = {"id": code, "units": row["units"]}
    case = _read_evidence(row, "evidence")
    if row.get("comparison_file") != case.get("comparison_file"):
        raise ValueError(f"{code} comparison evidence mismatch")
    for side in ("model", "comparison"):
        if side == "comparison" and row.get("comparison_file"):
            # A comparator can supply per-gene scores while the reader supplies
            # vectors of predictions for every gene. Check each scale separately.
            other = _read_evidence(row, "comparison")
            value = _flat_score(row, other, side, "comparison_")
        elif "groups" in case:
            groups = case["groups"]
            if (
                not groups
                or case["aggregation"] != row["aggregation"]
                or len(groups) != row["units"]
                or any(len(group[side]) != row["group_width"] for group in groups)
            ):
                raise ValueError(f"{code} {side} group metadata mismatch")
            value = mean(
                reduce_group(case["aggregation"], group[side], group.get("target"))
                for group in groups
            )
        else:
            value = _flat_score(row, case, side)
        if not math.isfinite(value) or not math.isclose(value, row[side], abs_tol=1e-10, rel_tol=0):
            raise ValueError(f"{code} {side} did not reproduce")
        result[side] = value
    return result
