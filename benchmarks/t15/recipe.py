"""Pair and order four anonymous cortical sections."""

from itertools import combinations, permutations

from ..t03.alignment import fit, sections


def prepare(data: dict) -> dict:
    return {
        "prompt": (
            "Four sections A-D form two close pairs separated by a wider gap. "
            "Rows are centered x,y (right,down) and four matched marker intensities "
            "in [0,1]. Infer the close pairs and serial order. Return pairs as two "
            "two-letter strings and order as one four-letter string. Use each letter "
            "once in each field. Either overall direction is valid."
        ),
        "inputs": sections(data, "ABCD", normalize=True),
    }


def baseline(data: dict) -> dict:
    samples = prepare(data)["inputs"]
    distances = {}
    for a, b in combinations("ABCD", 2):
        x, y = samples[a], samples[b]
        distances[a, b] = distances[b, a] = (fit(x, y)[1] + fit(y, x)[1]) / 2

    def objective(order):
        a, b, c, d = order
        return distances[a, b] + distances[c, d], distances[b, c], order

    order = "".join(min(permutations("ABCD"), key=objective))
    return {"pairs": [order[:2], order[2:]], "order": order}


def _check(value):
    if not isinstance(value, str) or sorted(value) != list("ABCD"):
        raise ValueError("Use each of ABCD exactly once")
    return value


def _pairs(value):
    return {frozenset(value[:2]), frozenset(value[2:])}


def score(reference: dict, prediction: dict) -> dict:
    target = _check(reference.get("order"))
    if not isinstance(prediction, dict) or set(prediction) != {"pairs", "order"}:
        raise ValueError("Expected pairs and order")
    order = _check(prediction["order"])
    pairs = prediction["pairs"]
    if not isinstance(pairs, list) or len(pairs) != 2 or not all(
        isinstance(p, str) and len(p) == 2 for p in pairs
    ):
        raise ValueError("Expected two two-letter strings")
    reported = _pairs(_check("".join(pairs)))
    return {"pair_success": int(reported == _pairs(target)),
            "full": int(order in (target, target[::-1])),
            "consistent": int(reported == _pairs(order))}
