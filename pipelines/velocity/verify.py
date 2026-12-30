"""Check T10 direction scores, paired cell IDs and direct replies without fitting a model."""

import csv
import gzip
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = HERE / "data"
TABLE = ROOT / "docs" / "velocity.csv"
TOL = 1e-10
ZERO = 1e-12


def require(ok, where):
    if not ok:
        raise ValueError(f"Check failed for {where}")


def rows(path):
    reader = gzip.open if path.suffix == ".gz" else open
    with reader(path, "rt", encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def vector(record, prefix):
    result = tuple(float(record[f"{prefix}{i}"]) for i in range(1, 9))
    require(all(math.isfinite(x) for x in result), "non-finite vector component")
    return result


def sign(x):
    return int(x > ZERO) - int(x < -ZERO)


def score(prediction, reference, simulated=False):
    """Mean directional sign credit and cosine use different conventions for zeros."""
    a, b = math.hypot(*prediction), math.hypot(*reference)
    require(b > 0 and (a == 0 or a > ZERO), "empty reference or near-zero residual")
    dot = math.fsum(x * y for x, y in zip(prediction, reference, strict=True))
    cosine = (dot / a) / b if a else 0.0
    pairs = zip(map(sign, prediction), map(sign, reference), strict=True)
    credit = sum(float(x == y) if simulated or (x and y) else 0.5 for x, y in pairs)
    return cosine, credit / len(prediction)


def check_number(observed, expected, label):
    require(math.isclose(observed, float(expected), rel_tol=0, abs_tol=TOL), label)


def verify():
    scores, raw, references = defaultdict(dict), {}, {}
    for r in rows(DATA / "vectors.csv.gz"):
        key = r["study"], r["method_key"]
        cell = r["cell_or_row_id"]
        require(cell and cell not in scores[key], (key, cell, "duplicate cell"))
        pred, ref = vector(r, "v"), vector(r, "ref")
        target = references.setdefault((key[0], cell), ref)
        for x, y in zip(ref, target, strict=True):
            check_number(x, y, (key, cell, "reference mismatch"))
        result = score(pred, ref, key[0] == "Simulated")
        for value, field in zip(result, ("cosine", "sign"), strict=True):
            check_number(value, r[field], (key, cell, field))
        scores[key][cell] = result
        raw[key, cell] = pred

    seen = set()
    for r in rows(TABLE):
        study = r["study"]
        pair = study, r["llm_key"], r["baseline_key"]
        require(pair not in seen, (pair, "duplicate comparison"))
        seen.add(pair)
        left = scores[study, pair[1]]
        right = scores[study, pair[2]]
        n = int(r["cells"])
        require(n > 0 and left.keys() == right.keys() and len(left) == n, pair)
        for name, group in [("llm", left), ("baseline", right)]:
            for idx, metric in enumerate(("cosine", "sign")):
                mean = math.fsum(v[idx] for v in group.values()) / n
                check_number(mean, r[f"{name}_{metric}"], (pair, name, metric))
        delta = [left[c][0] - right[c][0] for c in left]
        check_number(math.fsum(delta) / n, r["difference"], (pair, "difference"))
        wins = sum(d > TOL for d in delta)
        losses = sum(d < -TOL for d in delta)
        counts = tuple(int(r[k]) for k in ("llm_higher", "ties", "baseline_higher"))
        require(counts == (wins, n - wins - losses, losses), (pair, "paired counts"))

    replies, slots = set(), set()
    packet_sizes = Counter()
    for r in rows(DATA / "answers.csv"):
        reply = ((r["study"], r["method_key"]), r["cell_or_row_id"])
        slot = r["packet"], r["packet_row"]
        require(reply not in replies and slot not in slots, ("duplicate reply", slot))
        replies.add(reply)
        slots.add(slot)
        packet_sizes[r["packet"]] += 1
        require(reply in raw and raw[reply] == vector(r, "v"), ("answer", slot))
    require(len(packet_sizes) == 60 and set(packet_sizes.values()) == {12}, "packet sizes")

    # The 145 initial cells are in the same de-identified order in both editions.
    evidence = ROOT / "src" / "llm2bio" / "data" / "evidence"
    for file, comparison in (("t10.json", "OLS"), ("handbook-t10.json", "scv_page_deterministic")):
        case = json.loads((evidence / file).read_text(encoding="utf-8"))
        for column, method in [("model", "global_reader"), ("comparison", comparison)]:
            group = scores["Pancreas, initial", method]
            require(len(group) == len(case[column]) == 145, file)
            for i, expected in enumerate(case[column], 1):
                check_number(group[f"Q{i:03}"][0], expected, (file, column, i))
    require((len(seen), len(raw), len(replies)) == (87, 10945, 720), "release counts")
    return len(seen), len(raw), len(replies)


if __name__ == "__main__":
    comparisons, vectors, replies = verify()
    print(f"Verified {comparisons} comparisons, {vectors:,} vectors and {replies} direct answers.")
