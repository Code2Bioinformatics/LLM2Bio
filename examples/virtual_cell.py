"""Example extension: forecast a synthetic cell state at a hidden time.

This fixture exercises the registry. It reports no experimental finding.
"""

from __future__ import annotations

import json
from math import isfinite, sqrt
from typing import Any

from llm2bio import Recipe, Registry


def vector(values: Any) -> list[float]:
    if not isinstance(values, list) or not values:
        raise ValueError("Provide a nonempty marker vector")
    if not all(type(v) in (float, int) and isfinite(v) for v in values):
        raise ValueError("Markers must be finite numbers")
    return values


def prepare(data: dict) -> dict:
    start, current = vector(data["start"]), vector(data["current"])
    if len(start) != len(current):
        raise ValueError("Marker counts differ")
    return {
        "prompt": "Predict the next equally spaced vector of synthetic signals. "
                  "Return a JSON object with a single key, 'state'.",
        "inputs": {"t0": start, "t1": current},
    }


def baseline(data: dict) -> dict:
    """Persistence assumes no change after the last observation."""
    return {"state": prepare(data)["inputs"]["t1"]}


def score(reference: dict, prediction: dict) -> dict:
    true, guess = vector(reference["state"]), vector(prediction["state"])
    if len(true) != len(guess):
        raise ValueError("Prediction length does not match the target")
    return {"rmse": sqrt(sum((a - b) ** 2 for a, b in zip(true, guess)) / len(true))}


def example() -> dict:
    return {
        "data": {"start": [0.1, 0.5, 0.9], "current": [0.2, 0.4, 0.7]},
        "reference": {"state": [0.35, 0.25, 0.48]},
        "prediction": {"state": [0.3, 0.3, 0.5]},
    }


if __name__ == "__main__":
    tasks = Registry()
    tasks.register("virtual_cell", lambda: Recipe(prepare, score, baseline, example))
    print(json.dumps(tasks.get("virtual_cell").dry_run(), indent=2))
