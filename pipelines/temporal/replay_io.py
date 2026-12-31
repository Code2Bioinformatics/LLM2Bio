"""Read the rank-only release and write optional result tables."""
from __future__ import annotations

from collections import Counter
import csv
from hashlib import sha256
from importlib.resources import files
import json
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

DATA = Path(__file__).resolve().parent / "data"
CHECKSUMS = {
    "discovery_ranks.csv": "b4e90d524cdfd7efe7ae19a28bbfb68829b1fe38a55f334de2e5a77236975f2d",
    "panel_displays.csv": "3bca7990c17c4e0812e1d1ec1299adb77b5122323b8ac5fb3101838fbb255c96",
    "panel_ranks.csv": "13b5f1cc7addbf12812baa18f47fa6987a267f42c5f8108593a6ac1a99e184b2",
    "time_orders.csv": "1702a2815d93a6dd4285f909901b136e9bb4aeabed2cfb94854d3181872a7a01",
    "time_replication.csv": "b1de883c6da9e3570913a0a47b126ba1b5346e02cce088a0950b58afa35d6c35",
    "validation_ranks.csv": "236e004c85534d0a5114a281c8f3b82bc53348adc718f6be1cc0f730193445ac",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def records(filename: str) -> list[dict[str, str]]:
    text = (DATA / filename).read_text(encoding="ascii")
    require(sha256(text.encode("ascii")).hexdigest() == CHECKSUMS[filename],
            f"Checksum mismatch for {filename}")
    result = list(csv.DictReader(text.splitlines()))
    require(bool(result), f"No rows in {filename}")
    return result


def paired_ranks(target, scores):
    """Keep the joint ranks and their multiplicities, discarding presentation order."""
    truth = rankdata(target, method="dense")
    predictions = rankdata(scores, method="dense")
    return Counter(zip(truth, predictions, strict=True))


def task_summary(task, condition, target, model, comparison, metric):
    """Check each side against its own evidence, which may use a different row order."""
    from llm2bio import catalog, verify

    record = next(row for row in catalog() if row["id"] == task)
    verified, = verify(task)
    require(record["condition"] == condition, f"Unexpected {task} input")
    evidence = files("llm2bio").joinpath("data", "evidence")
    scores = {}
    for side, values in (("model", model), ("comparison", comparison)):
        filename = record.get("comparison_file") if side == "comparison" else None
        case = json.loads(evidence.joinpath(filename or record["evidence_file"]).read_bytes())
        group, = case.get("groups", [case])
        require(paired_ranks(target, values) == paired_ranks(group["target"], group[side]),
                f"{task} {side} ranks disagree with the task evidence")
        scores[side] = float(metric(target, values).statistic)
        np.testing.assert_allclose(scores[side], verified[side], rtol=0, atol=1e-12)
    return dict(task=task.upper(), condition=condition, metric=record["metric"],
                n=len(target), model=scores["model"], comparison_name=record["comparison_name"],
                comparison=scores["comparison"], delta=scores["model"] - scores["comparison"])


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
        with destinations[name].open("x", encoding="utf-8", newline="") as target:
            writer = csv.DictWriter(target, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)

