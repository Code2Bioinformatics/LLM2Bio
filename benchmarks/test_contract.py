"""Run every bundled case through both prediction paths without external data."""

import json
from importlib import import_module
from pathlib import Path

import pytest


def round_trip(value):
    assert isinstance(value, dict) and value
    return json.loads(json.dumps(value, allow_nan=False))


@pytest.mark.parametrize("task", [f"t{i:02d}" for i in range(1, 24)])
def test_case(task):
    recipe = import_module(f"benchmarks.{task}.recipe")
    example = Path(__file__).parent / task / "example.json"
    case = json.loads(example.read_text(encoding="ascii"))
    data = round_trip(case["data"])
    question = round_trip(recipe.prepare(data))
    assert isinstance(question["prompt"], str) and question["prompt"].strip()
    assert set(question) == {"prompt", "inputs"}
    # A caller may accidentally merge answer fields into a case. They must
    # either be rejected by schema validation or omitted from the question.
    try:
        extra = recipe.prepare(dict(data, reference="hidden", prediction="hidden"))
    except ValueError:
        pass
    else:
        assert round_trip(extra) == question
    assert data == case["data"]

    control = round_trip(recipe.baseline(data))
    assert data == case["data"]
    with pytest.raises(ValueError):
        recipe.score(round_trip(case["reference"]), {})
    for prediction in (case["prediction"], control):
        metrics = recipe.score(round_trip(case["reference"]), round_trip(prediction))
        round_trip(metrics)
