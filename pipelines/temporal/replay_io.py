"""Read the rank-only release and write optional result tables."""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent / "data"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def records(filename: str) -> list[dict[str, str]]:
    with (DATA / filename).open(encoding="ascii", newline="") as source:
        reader = csv.DictReader(source)
        result = list(reader)
    require(bool(result), f"No rows in {filename}")
    return result


def integers(text: str) -> np.ndarray:
    return np.asarray(text.split(), dtype=np.int64)


def validate_ranks(values: np.ndarray, width: int) -> None:
    require(values.shape == (width,), f"Expected {width} ordered values")
    distinct = np.unique(values)
    require(np.array_equal(distinct, np.arange(1, len(distinct) + 1)), "Invalid dense ranks")


def multiplicities(draws: int, blocks: int, seed: int) -> np.ndarray:
    """Count repeated selections in each whole-experiment resample."""
    rng = np.random.default_rng(seed)
    picks = rng.integers(blocks, size=(draws, blocks))
    weights = np.zeros((draws, blocks), dtype=np.int64)
    np.add.at(weights, (np.arange(draws)[:, None], picks), 1)
    return weights


def interval(values: np.ndarray) -> tuple[float, float]:
    require(np.isfinite(values).all(), "Undefined resampled estimate")
    low, high = np.quantile(values, [0.025, 0.975])
    return float(low), float(high)


def export(tables: dict[str, list[dict]], folder: Path) -> None:
    """Write new CSV files only. No files are created in a default run."""
    folder.mkdir(parents=True, exist_ok=True)
    destinations = {name: folder / f"{name}.csv" for name in tables}
    if any(path.exists() for path in destinations.values()):
        raise FileExistsError("One or more result files exist. Choose an empty directory.")
    for name, rows in tables.items():
        with destinations[name].open("x", encoding="ascii", newline="") as target:
            writer = csv.DictWriter(target, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)

