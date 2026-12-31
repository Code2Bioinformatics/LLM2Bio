"""Recompute paired endpoints from the released, de-identified contributions."""

from __future__ import annotations

from .metrics import reduce_group as _aggregate
from .selected import canonical_id, selected_catalog, verify_selected


def catalog(*, edition: str = "selected") -> list[dict]:
    """Return one input description and its paired evaluation per task."""
    if edition != "selected":
        raise ValueError(f"Unknown edition: {edition}")
    return selected_catalog()


def verify(key: str | None = None, *, edition: str = "selected") -> list[dict]:
    """Check file integrity, declared sample counts and both unrounded scores."""
    records = catalog(edition=edition)
    if key is not None:
        task = canonical_id(key)
        records = [row for row in records if row["id"] == task]
    if not records:
        raise ValueError(f"No published result for {key}")
    return [verify_selected(row) for row in records]
