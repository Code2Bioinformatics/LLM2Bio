"""Verify the spatial comparisons against recorded predictions and masks."""

from statistics import mean

import pytest

from llm2bio import verify
from pipelines.atlas import replay as atlas
from pipelines.layers import replay as layers
from pipelines.osmfish import replay as osmfish


@pytest.mark.parametrize("task, width, model, blocked", [
    ("t21", 217,
     [0.88360222, 0.46123396, 0.58919049, 0.36991079],
     [0.86429308, 0.44041483, 0.51072524, 0.35914364]),
    ("t22", 868,
     [0.73057962, 0.77558244, 0.79670789, 0.94342571],
     [0.70290842, 0.75863541, 0.73580693, 0.87688679]),
])
def test_osmfish_scores_are_paired_by_gene(task, width, model, blocked):
    row, scores = osmfish.replay(task)
    assert row["group_width"] == width
    assert list(scores) == ["Gad2", "Aldoc", "Plp1", "Tbr1"]
    # The blocked fits were checked from the loom file in prompt order.
    # Comparing only macro means would miss a swap of Gad2 and Aldoc.
    for key, expected in (("model", model), ("comparison", blocked)):
        values = [pair[key] for pair in scores.values()]
        assert values == pytest.approx(expected, abs=5e-9)
        assert mean(values) == pytest.approx(row[key], abs=1e-12)


def test_layer_baseline_is_separate_from_map_ablation():
    sections, changes = layers.replay()
    result, = verify("t14")
    assert len(sections) == 8
    for column, key in (("map_table", "model"), ("logistic", "comparison")):
        assert mean(r[column] for r in sections) == pytest.approx(result[key], abs=1e-12)
    assert mean(r["table"] for r in sections) == pytest.approx(0.6739296021438879, abs=1e-12)
    assert changes == {(True, True): 121, (True, False): 8,
                       (False, True): 35, (False, False): 28}


def test_atlas_main_comparison_excludes_anchors_and_whole_brain():
    result, = verify("t18")
    scores = atlas.replay()
    assert (scores["anchors"], scores["evaluated"]) == (17, 112)
    for arm, key in (("model", "model"), ("field", "comparison")):
        internal = mean(scores[arm][r] for r in ("OLF", "STR", "HPF", "TH", "CB"))
        assert internal == pytest.approx(result[key], abs=1e-12)
        assert scores[arm]["internal"] == pytest.approx(internal, abs=1e-12)
