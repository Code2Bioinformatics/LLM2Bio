import importlib.util
from pathlib import Path

import pytest

from llm2bio import Recipe


def test_forecast_extension():
    path = Path(__file__).resolve().parents[1] / "examples" / "virtual_cell.py"
    spec = importlib.util.spec_from_file_location("forecast", path)
    extension = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(extension)
    recipe = Recipe(extension.prepare, extension.score, extension.baseline, extension.example)
    result = recipe.dry_run()
    assert result["baseline_score"]["rmse"] > 0
    assert set(result["question"]["inputs"]) == {"t0", "t1"}
    with pytest.raises(ValueError):
        recipe.score({"state": [1, 2]}, {"state": [1]})
