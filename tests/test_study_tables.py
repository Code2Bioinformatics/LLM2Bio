"""Reconcile the public study tables offline, independently of the exporters."""

from collections import Counter, defaultdict
import csv
import json
import math
from pathlib import Path
import tomllib

import pytest
from scipy.stats import kendalltau

from llm2bio import catalog, verify


ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
DOCS = ROOT / "docs"
EVIDENCE = ROOT / "src/llm2bio/data/evidence"
TASKS = {row["id"].upper(): row for row in catalog()}
URLS = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["urls"]


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def task_index(path):
    """Reject duplicate or missing tasks before building the lookup."""
    records = read_csv(path)
    assert Counter(row["task"] for row in records) == Counter(TASKS.keys()), path.name
    return {row["task"]: row for row in records}


def task_with(conditions, *methods):
    matches = [key for key, rows in conditions.items() if set(methods) <= rows.keys()]
    assert len(matches) == 1, (methods, matches)
    return matches[0]


@pytest.fixture(scope="module")
def conditions():
    grouped = defaultdict(dict)
    for row in read_csv(REPORTS / "representations.csv"):
        task, key = row["task"], row["condition"]
        assert key.strip() and key not in grouped[task], (task, key)
        grouped[task][key] = row
    assert grouped.keys() == TASKS.keys()
    return grouped


@pytest.fixture(scope="module")
def controls():
    return task_index(REPORTS / "controls.csv")


@pytest.fixture(scope="module")
def public_tables():
    return (
        task_index(DOCS / f"results-{len(TASKS)}.csv"),
        task_index(DOCS / "task-tokenization.csv"),
        task_index(DOCS / "task-index.csv"),
    )


@pytest.fixture(scope="module")
def scores():
    return {row["id"].upper(): row for row in verify()}


@pytest.mark.parametrize("task", TASKS)
def test_descriptive_score_on_matched_cases(task, conditions, scores):
    study = TASKS[task]
    rows = conditions[task]
    assert len(rows) == study["selection_count"]
    for key, row in rows.items():
        assert row["representation"].strip()
        assert (row["metric"], row["direction"]) == (study["metric"], study["direction"])
        assert math.isfinite(float(row["score"]))
        # A tie still links exactly one recorded input to the task page.
        linked = key == study["condition"]
        assert row["in_summary"] == str(int(linked))
        if linked:
            path = (REPORTS / row["summary_evidence"]).resolve()
            assert path == EVIDENCE / study["evidence_file"]
        else:
            assert not row["summary_evidence"]
    summarize = {"higher": max, "lower": min}[study["direction"]]
    summary = summarize(float(row["score"]) for row in rows.values())
    assert float(rows[study["condition"]]["score"]) == summary == study["model"]
    assert summary == pytest.approx(scores[task]["model"], abs=1e-10)


@pytest.mark.parametrize("task", TASKS)
def test_control_gaps_hold_the_model_fixed(task, controls, scores):
    study, row = TASKS[task], controls[task]
    for field in ("metric", "direction", "comparison_name"):
        assert row[field] == study[field]
    filename = study.get("comparison_file", study["evidence_file"])
    assert (REPORTS / row["comparison_evidence"]).resolve() == EVIDENCE / filename
    for side in ("model", "comparison"):
        assert float(row[side]) == study[side]
        assert float(row[side]) == pytest.approx(scores[task][side], abs=1e-10)

    sign = {"higher": 1, "lower": -1}[study["direction"]]
    for side in ("comparison", "sensitivity"):
        assert row[f"{side}_name"].strip() and row[f"{side}_access"].strip()
        gap = sign * (study["model"] - float(row[side]))
        assert math.isfinite(gap)
        assert float(row[f"{side}_gap"]) == pytest.approx(gap, abs=1e-12)
    if row["comparison_name"] == row["sensitivity_name"]:
        assert float(row["sensitivity"]) == float(row["comparison"])
        assert row["sensitivity_access"] == row["comparison_access"]
    else:
        assert float(row["sensitivity_gap"]) < float(row["comparison_gap"])


def test_sensitivity_analysis_preserves_reported_substitutions(controls):
    # METHODS.md reports 14 alternative comparators. Copying the main columns
    # over every sensitivity column would otherwise leave all gap identities true.
    changed = [r for r in controls.values() if r["comparison_name"] != r["sensitivity_name"]]
    assert len(changed) == 14


@pytest.mark.parametrize("task", TASKS)
def test_published_inputs_results_and_links_agree(task, public_tables, conditions):
    result, inputs, index = (table[task] for table in public_tables)
    study = TASKS[task]
    code, packet = study["id"], study["packet"]
    site, repo = URLS["Homepage"].rstrip("/"), URLS["Repository"].rstrip("/")
    assert index["link"] == result["link"] == f"{site}/#{code}"
    assert inputs["example"] == result["example"] == index["example"] == f"{site}/#input-{code}"
    assert inputs["files"] == f"{repo}/tree/main/docs/inputs/{code}"
    assert (DOCS / "inputs" / code / "prompt.txt").is_file()
    for field in ("title", "topic", "question"):
        assert index[field] == inputs[field] == study[field]
    for field in ("mode", "packet_unit", "prepare", "display", "answer", "decode", "paper"):
        assert inputs[field] == study[field]
    assert int(inputs["png_files"]) == len(packet["images"])
    assert inputs["image_sizes"] == " | ".join(
        f"{image['width']}x{image['height']}" for image in packet["images"]
    )
    assert int(inputs["english_text_tokens"]) == packet["english_tokens"]
    assert int(inputs["archived_text_tokens"]) == packet["historical_text_tokens"]
    shared = ("title", "model_input", "sample", "metric", "direction", "comparison_name", "source")
    for field in shared:
        assert result[field] == inputs[field] == study[field]
    for field in ("model", "comparison"):
        assert float(result[field]) == float(inputs[field]) == study[field]
    for row in (result, inputs):
        assert int(row["recorded_conditions"]) == len(conditions[task])
    for field, path in (
        ("methods", REPORTS / "METHODS.md"),
        ("evidence", EVIDENCE / study["evidence_file"]),
        ("comparison_evidence", EVIDENCE / study.get("comparison_file", study["evidence_file"])),
    ):
        assert path.is_file()
        link = f"{repo}/blob/main/{path.relative_to(ROOT).as_posix()}"
        assert result[field] == inputs[field] == link


@pytest.fixture(scope="module")
def pairs():
    rows = read_csv(REPORTS / "paired-inputs.csv")
    keyed = {(row["task"], row["comparison"]): row for row in rows}
    assert len(keyed) == len(rows) and rows
    return keyed


def test_paired_correctness_tables(pairs):
    for key, row in pairs.items():
        assert row["task"] in TASKS and row["comparison"].strip(), key
        assert all(row[field].strip() for field in ("first_input", "second_input", "unit")), key
        assert row["first_input"] != row["second_input"], key
        n = int(row["n"])
        both, gain, loss, neither = (
            int(row[k]) for k in ("both_correct", "corrected", "new_errors", "both_wrong")
        )
        assert min(both, gain, loss, neither) >= 0 and n > 0, key
        assert n == both + gain + loss + neither, key
        assert int(row["first_correct"]) == both + loss, key
        assert int(row["second_correct"]) == both + gain, key
        # In a multiclass task one wrong label can change to another.
        changed_while_wrong = int(row["changed_predictions"]) - gain - loss
        assert 0 <= changed_while_wrong <= neither, key


@pytest.mark.parametrize(("comparison", "unit", "first", "second"), [
    ("matched display", "profile", "shuffled_table", "shuffled_traces_table"),
    ("different instructions and group counts per session", "profile",
     "numeric_profiles", "signed_traces_table"),
    ("microscopy added with reversed labels", "pair",
     "reversed_motion", "reversed_microscopy_motion"),
    ("different layouts with reversed labels", "pair",
     "reversed_microscopy", "reversed_microscopy_motion"),
    ("reversal and reordering", "pair", "microscopy_motion", "reversed_microscopy_motion"),
])
def test_paired_accuracies_match_conditions(conditions, pairs, comparison, unit, first, second):
    task = task_with(conditions, first, second)
    pair = pairs[task, comparison]
    assert pair["unit"] == unit
    n = int(pair["n"])
    assert n == TASKS[task]["group_width"]
    for method, field in ((first, "first_correct"), (second, "second_correct")):
        score = float(conditions[task][method]["score"])
        assert int(pair[field]) / n == pytest.approx(score, abs=1e-12)
    if unit == "pair":  # Two possible labels for each cell pair.
        assert int(pair["changed_predictions"]) == int(pair["corrected"]) + int(pair["new_errors"])


def test_islet_panel_counts_use_labels_instead_of_macro_f1(pairs, conditions):
    task = task_with(conditions, "ungrouped_markers")
    panel, shuffle = pairs[task, "marker panel"], pairs[task, "grouping and order"]
    assert panel["unit"] == shuffle["unit"] == "cell"
    data = json.loads((EVIDENCE / TASKS[task]["evidence_file"]).read_bytes())
    hits = sum(x == y for x, y in zip(data["model"], data["target"], strict=True))
    assert int(panel["n"]) == int(shuffle["n"]) == len(data["target"])
    assert panel["second_input"] == shuffle["first_input"]
    assert int(panel["second_correct"]) == int(shuffle["first_correct"]) == hits
    assert int(shuffle["second_correct"]) == hits
    assert int(shuffle["changed_predictions"]) == 0


def test_map_comparison_uses_paired_spot_labels(pairs, conditions):
    task = task_with(conditions, "local_table_section_maps")
    pair = pairs[task, "spatial context"]
    assert pair["unit"] == "spot"
    spots = read_csv(ROOT / "pipelines/layers/labels.csv")
    confusion = Counter(
        (r["table"] == r["reference"], r["map_table"] == r["reference"]) for r in spots
    )
    assert int(pair["n"]) == len(spots)
    assert int(pair["both_correct"]) == confusion[True, True]
    assert int(pair["corrected"]) == confusion[False, True]
    assert int(pair["new_errors"]) == confusion[True, False]
    assert int(pair["both_wrong"]) == confusion[False, False]
    assert int(pair["changed_predictions"]) == sum(r["table"] != r["map_table"] for r in spots)


def test_time_order_conditions_share_the_summary_sample(conditions):
    """Repeated displays of one sample do not constitute independent validation."""
    task = task_with(conditions, "marker_day_references")
    # These two representations were carried over from a separate study.
    assert {"marker_bars_16", "smoothed_module_table"} <= conditions[task].keys()
    # The additional draw uses other cells from the same donors. Never pool its
    # ranks with the original sample, even for conditions that share a name.
    ranks = read_csv(ROOT / "pipelines/temporal/data/time_orders.csv")
    for method, row in conditions[task].items():
        observations = [
            (int(record["day"]), int(rank))
            for record in ranks if record["method"] == method
            for rank in record["ordered_ranks"].split()
        ]
        assert len(observations) == TASKS[task]["group_width"], method
        days, values = zip(*observations)
        tau = kendalltau(days, values, variant="b").statistic
        assert float(row["score"]) == pytest.approx(tau, abs=1e-12), method
