import json
from pathlib import Path

import pytest

from .recipe import baseline, prepare, score


EXAMPLE = json.loads(Path(__file__).with_name("example.json").read_text(encoding="ascii"))
REF = EXAMPLE["reference"]
DATA = EXAMPLE["data"]


def test_pair_control():
    assert set(prepare(dict(DATA, order=REF["order"]))["inputs"]) == set("ABCD")
    result = score(REF, baseline(DATA))
    assert result["pair_success"] == result["consistent"] == 1


def test_independent_fields():
    assert score(REF, EXAMPLE["prediction"]) == dict(full=1, pair_success=1, consistent=1)
    assert score(REF, dict(order="ACBD", pairs=["AB", "CD"])) == dict(
        full=1, pair_success=0, consistent=0
    )
    assert score(REF, dict(order="CABD", pairs=["AC", "DB"])) == dict(
        full=0, pair_success=1, consistent=1
    )


@pytest.mark.parametrize("prediction", [{}, dict(order="ABCD", pairs=["AB", "BC"]),
                                         dict(order="AABC", pairs=["AB", "CD"])])
def test_invalid(prediction):
    with pytest.raises(ValueError):
        score(REF, prediction)
