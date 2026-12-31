"""Score T19 endpoint interpolation and test the contribution of cell density."""

from __future__ import annotations

import argparse
from itertools import permutations
import json
from pathlib import Path

import numpy as np
from scipy.spatial.distance import jensenshannon


DATA = Path(__file__).resolve().parent / "data"
ANCHORS = (2, 20)
DAYS = (5, 10, 15)
CHANNELS = ("density", "signal_1", "signal_2", "signal_3")
TOLERANCE = 1e-10


def _load(path: Path) -> dict:
    def unique(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError(f"Duplicate field in {path.name}")
        return obj

    return json.loads(path.read_text(encoding="ascii"), object_pairs_hook=unique)


def grids(data: dict, days: tuple, channels: tuple, *, probabilities: bool) -> np.ndarray:
    """Validate explicit day and channel names and return day × channel × row × column."""
    if not isinstance(data, dict) or set(data) != set(map(str, days)):
        raise ValueError(f"Expected days {days}")
    values = []
    for day in days:
        frame = data[str(day)]
        if not isinstance(frame, dict) or set(frame) != set(channels):
            raise ValueError(f"Unexpected channel set for day {day}")
        values.append([frame[name] for name in channels])
    array = np.asarray(values)
    if array.shape != (len(days), len(channels), 8, 16):
        raise ValueError("Expected 8 by 16 grids")
    if array.dtype.kind not in ("iuf" if probabilities else "iu"):
        raise ValueError("Expected numeric probabilities or integer reader outputs")
    array = array.astype(np.float64)
    if not np.isfinite(array).all() or np.any(array < 0):
        raise ValueError("Grid entries must be finite and nonnegative")
    totals = array.sum(axis=(-2, -1))
    if np.any(totals <= 0):
        raise ValueError("Every grid needs positive mass")
    if probabilities and not np.allclose(totals, 1.0, rtol=0, atol=1e-12):
        raise ValueError("Each probability grid must sum to one")
    return array


def normalize(values: np.ndarray) -> np.ndarray:
    """Normalize each day and channel independently over its spatial grid."""
    totals = values.sum(axis=(-2, -1), keepdims=True)
    if np.any(totals <= 0):
        raise ValueError("Cannot normalize an empty grid")
    return values / totals


def controls(visible: np.ndarray) -> dict[str, np.ndarray]:
    """Use only the two visible endpoints, in increasing day order."""
    early, late = visible
    start, end = ANCHORS
    weights = np.array([(day - start) / (end - start) for day in DAYS])[:, None, None, None]
    return {
        "mean": np.stack([(early + late) / 2] * len(DAYS)),
        "linear": (1 - weights) * early + weights * late,
        "nearest": np.stack([early if day - start <= end - day else late for day in DAYS]),
    }


def distance(predicted: np.ndarray, target: np.ndarray) -> np.ndarray:
    """Base-2 Jensen-Shannon distance along the 128 spatial bins of each map."""
    p = predicted.reshape(*predicted.shape[:-2], 128)
    q = target.reshape(*target.shape[:-2], 128)
    return jensenshannon(p, q, base=2, axis=-1)


def timing(cost: np.ndarray, predicted: np.ndarray, target: np.ndarray) -> dict:
    """Compare all assignments from predicted dates (rows) to observed dates (columns)."""
    orders = list(permutations(range(len(DAYS))))
    scores = np.array([cost[np.arange(len(DAYS)), order].mean() for order in orders])
    minimum = scores.min()
    best = np.abs(scores - minimum) <= TOLERANCE
    closest = cost <= cost.min(axis=1, keepdims=True) + TOLERANCE
    hits = np.trace(closest / closest.sum(axis=1, keepdims=True))

    dp = np.diff(predicted, axis=0)
    dt = np.diff(target, axis=0)
    denominator = np.linalg.norm(dp) * np.linalg.norm(dt)
    cosine = float(np.sum(dp * dt) / denominator) if denominator > 1e-14 else None
    return {
        "cost_matrix": cost.tolist(),
        "assignments": [
            {"days": [DAYS[i] for i in order], "cost": float(score)}
            for order, score in zip(orders, scores)
        ],
        "true_rank": 1 + int(np.count_nonzero(scores < scores[0] - TOLERANCE)),
        "best_count": int(best.sum()),
        "nearest_day_hits": float(hits),
        "change_cosine": cosine,
    }


def score_maps(predicted: np.ndarray, target: np.ndarray) -> dict:
    """Average four channel distances for each predicted and observed date pair."""
    pairwise = distance(predicted[:, None], target[None, :])
    idx = np.arange(len(DAYS))
    aligned = pairwise[idx, idx]
    return {
        "mean_js": float(aligned.mean()),
        "js_by_day_channel": aligned.tolist(),
        "timing": timing(pairwise.mean(axis=2), predicted, target),
    }


def score_rates(data: dict, hidden: np.ndarray, estimated_density: np.ndarray) -> dict:
    """Evaluate relative expression rates with predicted or measured density."""
    mask = np.asarray(data["common_mask"])
    if mask.dtype.kind != "b" or mask.shape != (8, 16) or mask.sum() != 83:
        raise ValueError("Expected the 83-bin timing mask")
    observed_density = hidden[:, :1]
    signal = hidden[:, 1:]
    if np.any(observed_density[:, :, mask] <= 0):
        raise ValueError("Every common bin needs positive density on every date")
    # Both measured maps are probabilities. Their ratio cancels section totals.
    target = 100 * signal[:, :, mask] / observed_density[:, :, mask]
    anchors = grids(data["anchor_rates"], ANCHORS, CHANNELS[1:], probabilities=False)
    rates = controls(anchors)
    rates["constant"] = np.full_like(signal, 100)
    for condition in ("E", "H"):
        repeats = []
        for run in ("1", "2", "3"):
            rate = grids(data[condition][run], DAYS, CHANNELS[1:], probabilities=False)
            repeats.append(rate)
            rates[condition + run] = rate
        rates[condition + "_median"] = np.median(repeats, axis=0)

    clocks = {}
    for name, rate in rates.items():
        pred = rate[:, :, mask]
        diff = pred[:, None] - target[None, :]
        cost = np.sqrt(np.mean(diff**2, axis=(2, 3)))
        clocks[name] = timing(cost, pred, target)

    def weighted_scores(density: np.ndarray, conditions: tuple[str, ...]) -> dict:
        values = {}
        for name, rate in rates.items():
            if name.startswith("H") and "H" not in conditions:
                continue  # H already saw measured intermediate density.
            values[name] = float(distance(normalize(rate * density), signal).mean())
        for condition in conditions:
            scores = [values[condition + run] for run in ("1", "2", "3")]
            values[condition + "_average"] = float(np.mean(scores))
        return values

    return {
        "common_bins": int(mask.sum()),
        "measured_density_js": weighted_scores(observed_density, ("E", "H")),
        "predicted_density_js": weighted_scores(estimated_density, ("E",)),
        "rate_rmse_timing": clocks,
    }


def replay(*, include_conditional: bool = False, data_dir: Path = DATA) -> dict:
    visible = grids(_load(data_dir / "visible.json"), ANCHORS, CHANNELS, probabilities=True)
    weights = grids(_load(data_dir / "reader.json"), DAYS, CHANNELS, probabilities=False)
    reader = normalize(weights)
    predictions = {"reader": reader, **controls(visible)}
    hidden = grids(_load(data_dir / "hidden.json"), DAYS, CHANNELS, probabilities=True)
    result = {
        "days": list(DAYS),
        "channels": list(CHANNELS),
        "scenario_a": {name: score_maps(p, hidden) for name, p in predictions.items()},
    }
    if include_conditional:
        data = _load(data_dir / "conditional.json")
        result["rate_follow_up"] = score_rates(data, hidden, reader[:, :1])
    return result


def report(result: dict) -> None:
    print("T19 | Four-channel distributions from days 2 and 20")
    print("Method      Mean JS distance    True rank    Tied best    Closest dates")
    for name, row in result["scenario_a"].items():
        clock = row["timing"]
        print(
            f"{name:<9}   {row['mean_js']:.12f}      {clock['true_rank']}/6"
            f"          {clock['best_count']}            {clock['nearest_day_hits']:g}/3"
        )
    print("\nReader assignments | Observed dates matched to predictions for days 5, 10 and 15")
    assignments = result["scenario_a"]["reader"]["timing"]["assignments"]
    for item in sorted(assignments, key=lambda x: x["cost"]):
        label = "  observed order" if item["days"] == list(DAYS) else ""
        print(f"{str(item['days']):<14}  {item['cost']:.12f}{label}")
    if "rate_follow_up" in result:
        rates = result["rate_follow_up"]
        measured = rates["measured_density_js"]
        inferred = rates["predicted_density_js"]
        print("\nDensity control | Three marker groups, mean JS over three readings")
        print(f"E with predicted density   {inferred['E_average']:.12f}")
        print(f"E with measured density    {measured['E_average']:.12f}")
        print(f"H with measured density    {measured['H_average']:.12f}")
        print("H also received measured intermediate density as input.")
        for condition in ("E", "H"):
            rows = rates["rate_rmse_timing"]
            ranks = [rows[condition + str(i)]["true_rank"] for i in (1, 2, 3)]
            print(f"{condition} rate RMSE ranks across three readings   {ranks}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--conditional", action="store_true",
                        help="Include the density control for expression-rate estimates")
    parser.add_argument("--json", action="store_true", help="Print all distances and assignments")
    args = parser.parse_args()
    result = replay(include_conditional=args.conditional)
    if args.json:
        print(json.dumps(result, allow_nan=False, indent=2))
    else:
        report(result)


if __name__ == "__main__":
    main()
