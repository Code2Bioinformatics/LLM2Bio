"""Recompute T10 estimates from eight-coordinate directions, with no model calls."""

import csv
import gzip
import json
import math
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = HERE / "data"
CATALOG = ROOT / "src/llm2bio/data"
TABLE = ROOT / "reports/velocity-study.csv"
TOL = 1e-10
ZERO = 1e-12

MAIN = "Pancreas 145"
MASKED = "Pancreas 145 masked"
OTHER = "Pancreas 159"
SPLIT = "Pancreas 159 split"
HUMAN = "Human RPE1, named"
ANONYMOUS = "Human RPE1, anonymous"
MOUSE = "Mouse ESC"
SIMULATED = "Simulated"
SIZES = {MAIN: 145, MASKED: 145, OTHER: 159, SPLIT: 159,
         HUMAN: 96, ANONYMOUS: 48, MOUSE: 96, SIMULATED: 48}

# Each comparison is within one cell set and one scoring reference.
# "left" and "right" define subtraction, independent of which value is larger.
PAIRS = [
    (MAIN, "S atlas", "scVelo groups", "T10", "Atlas vs four grouped S/U fits"),
    (MAIN, "S atlas", "scVelo full", "Data access", "Full-library scVelo"),
    (MAIN, "S atlas", "scVelo rescaled", "Scale", "Full fit divided by spliced standard deviations"),
    (MAIN, "S atlas", "S table", "Context", "Same panel, added atlas and revised wording"),
    (MAIN, "S/U atlas", "S/U table", "Context", "Same panel, added atlas and revised wording"),
    (MAIN, "S/U atlas", "S atlas", "RNA layers", "Unspliced measurements and phase plots added"),
    (MAIN, "S markers", "S/U markers", "RNA layers", "Named table with eight context genes"),
    (MAIN, "S/U ranks", "S/U markers", "Scaling", "Percentiles vs relative expression"),
    (MAIN, "S/U tracks named", "S/U tracks unnamed", "Labels", "Gene names and developmental context"),
    (MAIN, "S/U tracks unnamed", "S/U unnamed", "Display", "Bar charts and revised instructions"),
    (MASKED, "S atlas", "S table", "Reference", "Same predictions, masked-feature neighbors"),
    (OTHER, "S atlas", "S table", "Context", "Same panel, added atlas and revised wording"),
    (OTHER, "S/U atlas", "S/U table", "Context", "Same panel, added atlas and revised wording"),
    (OTHER, "S/U atlas", "S atlas", "RNA layers", "Unspliced measurements and phase plots added"),
    (OTHER, "S atlas", "scVelo rescaled", "Control", "Full-library scVelo with gene scaling"),
    (OTHER, "S atlas", "Linear residual", "Control", "Rescaled full-library regression"),
    (OTHER, "S atlas", "All rising", "Control", "A fixed positive vector for every cell"),
    (SPLIT, "S atlas", "S table", "Atlas", "Identical query text, added spliced background"),
    (SPLIT, "S high contrast", "S atlas", "Contrast", "Only the opacity of background bins changed"),
    (SPLIT, "S stage cues", "scVelo rescaled", "Stage cues", "Explicit developmental hints with the spliced table"),
    (SPLIT, "S atlas", "scVelo rescaled", "Control", "Full fit on input half with gene scaling"),
    (SPLIT, "S atlas", "Linear residual", "Control", "Rescaled regression on input half"),
    (HUMAN, "LLM.R", "LLM.N", "Profiles", "Eight ordered profiles vs none"),
    (HUMAN, "LLM.N", "n96_query_k30_deterministic.chain", "Control", "scVelo on 96 cells"),
    (HUMAN, "LLM.N", "n1071_unlabeled_k30_dynamical.chain", "Control", "Dynamical scVelo on 1,071 cells"),
    (HUMAN, "LLM.R", "landmark.gaussian", "Control", "Same eight profiles for Gaussian matching"),
    (HUMAN, "LLM.R", "dev.kernel_ridge", "Control", "Kernel ridge using 448 development labels"),
    (MOUSE, "LLM.M", "LLM.N", "Profiles", "Three mouse profiles vs none"),
    (MOUSE, "LLM.H", "LLM.N", "Profiles", "Eight human profiles vs none"),
    (MOUSE, "LLM.M", "M.ridge", "Control", "Ridge regression using 90 development labels"),
    (MOUSE, "LLM.N", "scVelo.query_k30", "Control", "Deterministic scVelo on 96 cells"),
    (MOUSE, "LLM.N", "negative", "Control", "A fixed negative vector for every cell"),
    (ANONYMOUS, "P.LLM", "V.LLM", "Display", "Same S/U values in a table vs an image, order changed"),
    (ANONYMOUS, "P.LLM", "X.LLM", "Pairing", "Matched vs shuffled unspliced profiles"),
    (ANONYMOUS, "S.LLM", "P.LLM", "RNA layers", "Spliced table vs paired table"),
    (SIMULATED, "llm", "calibrated_residual", "Derivative", "Noisy counts and one known equilibrium"),
    (SIMULATED, "llm", "ols_residual", "Derivative", "Regression fitted on displayed counts"),
]


def require(ok, where):
    if not ok:
        raise ValueError(f"T10 verification failed for {where}")


def rows(path):
    reader = gzip.open if path.suffix == ".gz" else open
    with reader(path, "rt", encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def vector(record, prefix):
    values = tuple(float(record[f"{prefix}{i}"]) for i in range(1, 9))
    require(all(math.isfinite(x) for x in values), "non-finite coordinate")
    return values


def sign(x):
    return int(x > ZERO) - int(x < -ZERO)


def cosine(a, b):
    length = math.hypot(*a) * math.hypot(*b)
    if not length:
        return 0.0
    return math.fsum(x * y for x, y in zip(a, b, strict=True)) / length


def check_number(observed, expected, label):
    require(math.isclose(observed, float(expected), rel_tol=0, abs_tol=TOL), label)


def mean(values):
    return math.fsum(values) / len(values)


def load_vectors():
    predictions, references, strata = defaultdict(dict), {}, {}
    for r in rows(DATA / "vectors.csv.gz"):
        study, method, cell = r["study"], r["method"], r["cell"]
        key, query = (study, method), (study, cell)
        require(study in SIZES and cell not in predictions[key], (key, cell))
        pred, ref = vector(r, "v"), vector(r, "ref")
        require(math.hypot(*ref) > ZERO, ("empty reference", key, cell))
        require(math.hypot(*pred) > ZERO or not any(pred), ("near-zero prediction", key, cell))
        require(strata.setdefault(query, r["stratum"]) == r["stratum"], ("stratum", query))
        for x, y in zip(ref, references.setdefault(query, ref), strict=True):
            check_number(x, y, ("reference", query))
        predictions[key][cell] = pred
    expected = {(st, m) for st, a, b, *_ in PAIRS for m in (a, b)}
    require(set(predictions) == expected, "method coverage")
    for (study, method), batch in predictions.items():
        ids = {f"Q{i:03}" for i in range(1, SIZES[study] + 1)}
        require(set(batch) == ids, ("cell coverage", study, method))
    for m in ("S atlas", "S table"):
        require(predictions[MAIN, m] == predictions[MASKED, m], ("rescoring", m))
    return predictions, references, strata


def verify_answers(predictions):
    """Check all direct replies on the two species' cycle panels and simulation."""
    seen, slots = set(), set()
    sizes = Counter()
    for r in rows(DATA / "answers.csv"):
        key = r["study"], r["method_key"]
        cell = r["cell_or_row_id"]
        item, slot = (key, cell), (r["packet"], r["packet_row"])
        require(item not in seen and slot not in slots, ("duplicate reply", item, slot))
        seen.add(item)
        slots.add(slot)
        sizes[slot[0]] += 1
        require(predictions[key][cell] == vector(r, "v"), ("reply", slot))
    require(len(sizes) == 60 and set(sizes.values()) == {12}, "reply coverage")
    return len(seen)


def verify_catalog(predictions, refs):
    """Reconcile the atlas and control row orders with the public T10 records."""
    entries = json.loads((CATALOG / "selected.json").read_text(encoding="utf-8"))
    row, = [r for r in entries if r["id"] == "t10"]
    def evidence(side):
        blob = (CATALOG / "evidence" / row[side + "_file"]).read_bytes()
        require(sha256(blob).hexdigest() == row[side + "_sha256"], side + " checksum")
        return json.loads(blob)

    atlas = evidence("evidence")["groups"]
    control = evidence("comparison")["comparison"]
    require(len(atlas) == len(control) == row["units"] == 145, "catalog units")
    slots, locations, seen = {}, set(), set()
    for r in rows(DATA / "atlas-rows.csv"):
        st, cid = r["study"], r["cell"]
        page, pos = int(r["atlas_page"]), int(r["atlas_row"])
        slot = (st, page, pos)
        require((st, cid) not in seen and slot not in slots, ("page map", slot))
        require(st in (MAIN, OTHER) and (st, cid) in refs, ("query", st, cid))
        slots[slot] = cid
        seen.add((st, cid))
        if st != MAIN:
            require(not r["control_position"], ("control outside main", slot))
            continue
        item = atlas[int(cid[1:]) - 1]
        require(tuple(item["model"]) == predictions[MAIN, "S atlas"][cid], ("grades", cid))
        for x, y in zip(item["target"], refs[MAIN, cid], strict=True):
            check_number(x, y, ("atlas direction", cid))
        idx = int(r["control_position"])
        require(1 <= idx <= 145 and idx not in locations, ("control position", idx))
        locations.add(idx)
        scored = cosine(predictions[MAIN, "scVelo groups"][cid], refs[MAIN, cid])
        check_number(scored, control[idx - 1], ("scVelo direction", cid))
    expected = {(st, p, k) for st in (MAIN, OTHER)
                for p in range(1, 7)
                for k in range(1, 1 + SIZES[st] // 6 + int(p <= SIZES[st] % 6))}
    require(slots.keys() == expected and len(locations) == 145, "six-page layouts")
    for key, field in [("S atlas", "model"), ("scVelo groups", "comparison")]:
        scores = [cosine(v, refs[MAIN, i]) for i, v in predictions[MAIN, key].items()]
        check_number(mean(scores), row[field], ("T10", field))
    return slots


def split_reference(refs, strata):
    """All endpoint displacements for a fixed origin in the same assigned branch."""
    origins = {}
    for r in rows(DATA / "split-origins.csv"):
        cell = r["cell"]
        require(cell not in origins and (SPLIT, cell) in refs, ("split origin", cell))
        origins[cell] = vector(r, "s")
    require(len(origins) == SIZES[SPLIT], "count split")
    endpoints = {c: tuple(a + b for a, b in zip(x, refs[SPLIT, c], strict=True))
                 for c, x in origins.items()}
    return {c: [tuple(b - a for a, b in zip(x, y, strict=True))
                for j, y in endpoints.items() if strata[SPLIT, c] == strata[SPLIT, j]]
            for c, x in origins.items()}


def calculate(preds, refs, strata):
    alternative = split_reference(refs, strata)
    cosines, signs, reassigned = {}, {}, {}
    for (st, method), batch in preds.items():
        key = st, method
        by_cell, sign_scores, alternative_scores = {}, [], []
        for cid, v in batch.items():
            ref = refs[st, cid]
            by_cell[cid] = cosine(v, ref)
            for a, b in zip(map(sign, v), map(sign, ref), strict=True):
                sign_scores.append(float(a == b) if st == SIMULATED or a * b else 0.5)
            if st == SPLIT:
                alternative_scores.append(mean([cosine(v, d) for d in alternative[cid]]))
        cosines[key] = by_cell
        signs[key] = mean(sign_scores)
        if st == SPLIT:
            reassigned[key] = mean(alternative_scores)
    results = []
    for st, a, b, question, contrast in PAIRS:
        left, right = cosines[st, a], cosines[st, b]
        delta = [left[c] - right[c] for c in left]
        above = sum(d > TOL for d in delta)
        below = sum(d < -TOL for d in delta)
        results.append(dict(
            study=st, cells=len(left), question=question, contrast=contrast, left=a, right=b,
            left_cosine=mean(left.values()), right_cosine=mean(right.values()),
            difference=mean(delta), left_higher=above, tied=len(left) - above - below,
            right_higher=below, left_sign=signs[st, a], right_sign=signs[st, b],
            left_reassigned=reassigned.get((st, a), ""), right_reassigned=reassigned.get((st, b), ""),
        ))
    return results


def write_summary():
    """Emit the comparison table for publication after data preparation."""
    summary = calculate(*load_vectors())
    with TABLE.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(summary[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(summary)


def verify():
    predictions, references, strata = load_vectors()
    n_replies = verify_answers(predictions)
    verify_catalog(predictions, references)
    summary = calculate(predictions, references, strata)
    for expected, r in zip(summary, rows(TABLE), strict=True):
        require(expected.keys() == r.keys(), "study columns")
        for field, value in expected.items():
            if isinstance(value, float):
                check_number(value, r[field], (field, r["contrast"]))
            else:
                require(str(value) == r[field], (field, r["contrast"]))
    return len(summary), sum(map(len, predictions.values())), n_replies


if __name__ == "__main__":
    comparisons, vectors, replies = verify()
    print(f"Verified T10 and {comparisons} paired comparisons using {vectors:,} vectors.")
    print(f"Checked {replies} direct answers on the cell-cycle and simulation panels.")
