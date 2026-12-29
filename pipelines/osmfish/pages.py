"""Generate English questions and validate recorded or replacement answers."""
import json
import math
from pathlib import Path

from rebuild import GUIDES, TARGETS, digest

ANSWER_SHA = "c8b00dcde46581da7559b63048d1595fb224f38fe2b8e5ed412cacb803706442"
LAYOUT = {key: (217, 10) if key in "AGH" else (868, 40) for key in "AGHPQ"}


def fields(values):
    return ",".join(map(str, values))


def reference_lines(ref):
    a, b, c = ref["threshold"]
    bounds = [f"area <= {a}", f"{a} < area <= {b}", f"{b} < area <= {c}", f"area > {c}"]
    yield ("Reference from 3,495 other positions in this section, by area. "
           "Each group gives its size, target means and detection percentages in target order.")
    for label, n, mean, rate in zip(bounds, ref["counts"], ref["means"], ref["percent"]):
        yield f"{label}   n={n}   means {fields(mean)}   percent {fields(rate)}"


def instructions(key, ref):
    yield f"Mouse somatosensory cortex. Target order is {fields(TARGETS)}."
    if key in "PQ":
        yield ("Each row shows one cell's area in square micrometers and guide RNA counts "
               f"in this order: {fields(GUIDES)}. Estimate the probability of detecting at "
               "least one molecule of each target. Return four integer percentages from "
               "0 to 100 per cell. Score each target separately.")
    else:
        yield ("Each row gives four target molecule totals in one 40-micrometer square, "
               "then four cells separated by '/'. Cell fields start with local x and y in "
               "micrometers and cell area in square micrometers.")
        if key != "A":
            yield f"Cell fields continue with guide RNA counts in this order: {fields(GUIDES)}."
        yield ("Allocate each target total among the four cells. For each row give four "
               "arrays in target order, each with four nonnegative weights in cell order. "
               "Weights are normalized for scoring. Use [1,1,1,1] if uncertain. "
               "For a zero total you may substitute null for that target's array.")
    if key in "HQ":
        yield from reference_lines(ref)
    yield ("Return only a JSON array of answers in row order. Use this page alone, "
           "without code or external references. Row numbers carry no biological meaning.")


def question(key, data, i):
    if key in "PQ":
        return fields([data["area"][i], *data["guide"][i]])
    cells = []
    for j in range(4):
        values = [*data["local"][i, j], data["area"][i, j]]
        if key != "A":
            values.extend(data["guide"][i, j])
        cells.append(fields(values))
    return fields(data["total"][i]) + "    " + " / ".join(cells)


def write_pages(folder, grid, cells, reference):
    """Only the explicitly named fields in question() reach the prompts."""
    for key, (n, size) in LAYOUT.items():
        dest = folder / key
        dest.mkdir(parents=True)
        data = cells if key in "PQ" else grid
        for page, start in enumerate(range(0, n, size), 1):
            lines = [*instructions(key, reference), ""]
            for i in range(start, min(start + size, n)):
                lines.append(f"{i-start+1:02d}  " + question(key, data, i))
            (dest / f"{page:02d}.txt").write_text(
                "\n".join(lines) + "\n", encoding="ascii", newline="\n")


def unique_keys(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return dict(pairs)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)


def read_pages(folder):
    results = {}
    for directory in sorted(folder.iterdir()):
        if not directory.is_dir():
            continue
        key = directory.name
        if key not in LAYOUT:
            raise ValueError(f"Unknown answer directory {key}")
        n, size = LAYOUT[key]
        files = [directory / f"{i:02d}.json" for i in range(1, math.ceil(n / size) + 1)]
        if sorted(directory.glob("*.json")) != files:
            raise ValueError(f"Expected pages 01.json through 22.json for {key}")
        rows = []
        for path in files:
            page = read_json(path)
            required = min(size, n - len(rows))
            if not isinstance(page, list) or len(page) != required:
                raise ValueError(f"Expected {required} rows in {key}/{path.name}")
            rows.extend(page)
        results[key] = rows
    return results


def valid_weights(values):
    try:
        return (isinstance(values, list) and len(values) == 4
                and all(type(v) in (int, float) and math.isfinite(v) and v >= 0 for v in values)
                and math.isfinite(math.fsum(values)))
    except OverflowError:
        return False


def load_answers(totals, path=None):
    archived = path is None
    path = Path(__file__).with_name("predictions.json") if archived else path
    data = read_pages(path) if path.is_dir() else read_json(path)
    if not isinstance(data, dict) or not data or not set(data) <= LAYOUT.keys():
        raise ValueError("Supply at least one complete condition from A, G, H, P, Q")
    for key, rows in data.items():
        n, _ = LAYOUT[key]
        if not isinstance(rows, list) or len(rows) != n:
            raise ValueError(f"Expected {n} rows for {key}")
        for i, row in enumerate(rows):
            error = f"Invalid {key} answer in row {i+1}"
            if not isinstance(row, list) or len(row) != 4:
                raise ValueError(error)
            if key in "PQ":
                if not all(type(x) is int and 0 <= x <= 100 for x in row):
                    raise ValueError(error + ". Expected four integer percentages")
            else:
                for j, weights in enumerate(row):
                    if weights is None and totals[i, j] == 0:
                        row[j] = [0] * 4
                    elif not valid_weights(weights):
                        raise ValueError(error + ". Expected four nonnegative weights per target")
    if archived and digest(data) != ANSWER_SHA:
        raise ValueError("Recorded answers differ from the archive")
    return data
