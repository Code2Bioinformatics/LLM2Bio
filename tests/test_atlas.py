from pathlib import Path
import runpy

import pytest

from llm2bio import verify


def test_overlap_scores_rebuilt_from_volumes():
    path = Path(__file__).resolve().parents[1] / "pipelines" / "atlas" / "replay.py"
    result = runpy.run_path(str(path))["replay"]()
    target = verify("t18")[0]
    assert (result["anchors"], result["evaluated"]) == (17, 112)
    assert result["model"]["internal"] == pytest.approx(target["model"], abs=1e-12)
    assert result["field"]["internal"] == pytest.approx(target["comparison"], abs=1e-12)
    assert result["model"]["Brain"] < result["field"]["Brain"]
