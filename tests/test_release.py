import json
from pathlib import Path

import pytest

from llm2bio import Registry, catalog, tasks, verify
from llm2bio.cli import load, main
from llm2bio.results import _aggregate


def test_all_public_evidence():
    scores = verify()
    assert len(scores) == 23
    assert {r["id"] for r in scores} == {r["id"] for r in catalog()}
    assert all(r["id"] in tasks for r in scores)


def test_real_and_rounded_ties():
    same = verify("T06")[0]
    assert same["model"] == same["comparison"]
    near = verify("t18")[0]
    assert near["model"] != near["comparison"]
    assert abs(near["model"] - near["comparison"]) == pytest.approx(0.00011652552502417)


@pytest.mark.parametrize("task", list(tasks))
def test_demo(task):
    demo = tasks.get(task).dry_run()
    encoded = json.dumps(demo, allow_nan=False)
    assert json.loads(encoded)["kind"] == "synthetic example"
    assert set(demo["question"]) == {"inputs", "prompt"}


def test_import_is_constrained():
    registry = Registry()
    registry.register("demo", lambda: tasks.get("t02"))
    assert registry.get("Demo").score is tasks.get("t02").score
    with pytest.raises(ValueError):
        registry.register("demo", lambda: None)
    with pytest.raises(ValueError):
        registry.register("../escape", lambda: None)
    with pytest.raises(ValueError):
        registry.get("importlib")


@pytest.mark.parametrize("payload", ['{"a":1,"a":2}', '{"x":NaN}', '{"x":1e999}', "[]"])
def test_strict_json(tmp_path, payload):
    path = tmp_path / "input.json"
    path.write_text(payload, encoding="utf-8")
    with pytest.raises(ValueError):
        load(path)


def test_reject_invalid_aggregates():
    for rule, x in (("mean", []), ("mean", [float("nan")]), ("rmse", [-1])):
        with pytest.raises(ValueError):
            _aggregate(rule, x)


def test_separate_inputs(tmp_path, capsys):
    recipe = tasks.get("t14")
    sample = recipe.example()

    def export(key):
        path = tmp_path / (key + ".json")
        path.write_text(json.dumps(sample[key]), encoding="utf-8")
        return str(path)

    assert main(["prepare", "T14", export("data")]) == 0
    question = json.loads(capsys.readouterr().out)
    assert question == recipe.prepare(sample["data"])
    assert main(["score", "t14", export("reference"), export("prediction")]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result == recipe.score(sample["reference"], sample["prediction"])
    with pytest.raises(SystemExit):
        main(["score", "t14", export("reference"), export("reference")])
