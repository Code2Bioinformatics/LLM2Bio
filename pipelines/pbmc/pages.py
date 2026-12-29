"""English adaptations of the Chinese prompts and strict response validation."""
import json
import math
from pathlib import Path

from rebuild import CODES, digest


ANSWER_SHA = "da64bd90845be5d9d097463471a48346a743be22c399854888dba87e058f28b9"
PAGES = {"S": (8, 32), "P": (10, 12), "R": (10, 12)}
HEAD = (
    "English adaptation of the original Chinese task.\n"
    "The human peripheral blood immune cell sources are B (CD19+ B cells), "
    "M (CD14+ monocytes), T (CD4+ helper T cells) and N (CD56+ natural killer cells). "
    "Values are raw marker UMI counts. A zero means no detection."
)
SINGLE = (
    "Each row describes an independent cell. Use your biological knowledge to infer "
    "its most likely source. Choose one even when evidence is weak. Return only a JSON "
    "array of 32 strings in row order, each B, M, T or N. Do not use code or external "
    "references."
)
MIXTURE = (
    "Each row sums UMIs over all cells in one mixture. The column n gives the actual "
    "number of cells. Estimate the fraction of cells from each source. Consider gene "
    "abundance, detection rates and cross-expression. A source can be absent. Return "
    "only a JSON array of 12 rows in order. Each row must contain four nonnegative "
    "numbers in B, M, T, N order, summing to 1 or 100. Alternatively give counts "
    "summing to n. Do not use code or external references.\n"
    "Markers are grouped by association with B | M | T | N in a fixed order. "
    "Expression within a group need not be exclusive to its source."
)
REFERENCE = (
    "Additional reference. Mean per-cell UMIs for 512 distinct cells from each "
    "source, in the same gene order."
)


def write_pages(folder, *, genes, groups, order, singles, mx, n, means):
    """Accept only the information allowed in the three input conditions."""
    def blocks(values):
        return " | ".join(" ".join(str(v) for v, g in zip(values, groups) if g == j)
                          for j in range(4))

    for key, (pages, size) in PAGES.items():
        target = folder / key
        target.mkdir(parents=True)
        for page in range(pages):
            lines = [HEAD]
            if key == "S":
                lines += [SINGLE, "ID  " + " ".join(genes[order])]
                for row, x in enumerate(singles[page*size:(page+1)*size], 1):
                    lines.append(f"{row:02d}  " + " ".join(map(str, x[order])))
            else:
                lines.extend([MIXTURE, blocks(genes)])
                if key == "R":
                    lines.append(REFERENCE)
                    for code, ref in zip(CODES, means):
                        lines.append(code + "    " + blocks([f"{v:.3f}" for v in ref]))
                lines.append("ID  n   Total UMIs by gene")
                for row in range(size):
                    i = page * size + row
                    lines.append(f"{row+1:02d}  {n[i]:2d}  " + blocks(mx[i]))
            (target / f"{page+1:02d}.txt").write_text(
                "\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def unique_keys(pairs):
    if len(pairs) != len(dict(pairs)):
        raise ValueError("Duplicate answer keys")
    return dict(pairs)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)


def read_pages(folder):
    answers = {}
    for key, (pages, size) in PAGES.items():
        target = folder / key
        if not target.is_dir():
            continue
        filenames = [f"{j:02d}.json" for j in range(1, pages + 1)]
        if sorted(path.name for path in target.glob("*.json")) != filenames:
            raise ValueError(f"Expected pages 01.json through {pages:02d}.json for {key}")
        responses = []
        for name in filenames:
            values = read_json(target / name)
            if not isinstance(values, list) or len(values) != size:
                raise ValueError(f"Expected {size} rows in {key}/{name}")
            responses.extend(values)
        answers[key] = responses
    return answers


def load_answers(path=None):
    """Accept any complete subset of conditions, without filling gaps from the archive."""
    archived = path is None
    if archived:
        path = Path(__file__).with_name("predictions.json")
    answers = read_pages(path) if path.is_dir() else read_json(path)
    if not isinstance(answers, dict) or not answers or not set(answers) <= PAGES.keys():
        raise ValueError("Supply at least one complete condition from S, P, R")
    for key, values in answers.items():
        pages, size = PAGES[key]
        if not isinstance(values, list) or len(values) != pages * size:
            raise ValueError(f"{key} requires exactly {pages * size} predictions")
        for row, v in enumerate(values, 1):
            if key == "S":
                if not isinstance(v, str) or len(v) != 1 or v not in CODES:
                    raise ValueError(f"Expected B, M, T or N in S row {row}")
            else:
                try:
                    valid = (isinstance(v, list) and len(v) == 4
                             and all(type(x) in (float, int) and math.isfinite(x)
                                     and x >= 0 for x in v) and math.isfinite(sum(v)))
                except OverflowError:
                    valid = False
                if not valid:
                    raise ValueError(f"Expected four finite nonnegative weights in {key} row {row}")
    if archived and digest(answers) != ANSWER_SHA:
        raise ValueError("The archived predictions have changed")
    return answers
