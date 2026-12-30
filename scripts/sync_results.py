"""Keep the web explorer, results table and CSV aligned with the verified catalog."""

import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "src" / "llm2bio" / "data"
SITE = ROOT / "docs"
sys.path.insert(0, str(ROOT / "src"))
from llm2bio.results import catalog


def handbook_table(rows):
    lines = [
        "# Archived handbook · 33 tasks", "",
        "For the current study, see the [38 task inputs](../docs/inputs/) and "
        "[paired scores](../docs/results-38.csv).", "",
        "[Task handbook](../docs/LLM2Bio-33-Task-Handbook.pdf) · "
        "[Primary scores](../docs/results-33.csv) · "
        "[212 additional comparisons](../docs/comparisons.csv) · "
        "[RNA velocity study](../pipelines/velocity/) · [Original paper table](RESULTS.md)", "",
        "Each task has one selected comparison. The model scored better on 14 tasks, "
        "the comparator on 15, and the unrounded scores tied on four. The arrows show "
        "the preferred direction. Some tasks share samples. Metrics and training data vary by task.", "",
        "Run `llm2bio verify --edition handbook` to recompute both scores in every row. "
        "The task ID opens the corresponding PDF page. The evidence link opens the "
        "paired contributions used by the verifier.", "",
        "| ID | Task | Sample | Metric | Model | Comparison | Compared with | Data |",
        "|:---|:---|:---|:---|---:|---:|:---|:---|",
    ]
    for r in rows:
        page = f"../docs/LLM2Bio-33-Task-Handbook.pdf#page={r['handbook_page']}"
        proof = "../src/llm2bio/data/evidence/" + r["evidence_file"]
        arrow = "↑" if r["direction"] == "higher" else "↓"
        lines.append(
            f"| [{r['id'].upper()}]({page}) | {r['title']} | {r['sample']} | "
            f"{r['metric']} {arrow} | {r['model']:.4f} | {r['comparison']:.4f} | "
            f"{r['comparison_name']} | [Evidence]({proof}) |"
        )
    lines += [
        "", "## Changes from the first edition", "",
        "All 23 original model scores are unchanged. The handbook changes the selected "
        "comparator in three rows. The paper results and their evidence remain available "
        "through `llm2bio verify`.", "",
        "| Task | Paper comparator | Handbook comparator |",
        "|:---|:---|:---|",
    ]
    original = {r["id"]: r for r in catalog()}
    for r in rows:
        old = original.get(r["id"])
        if old and r["comparison"] != old["comparison"]:
            lines.append(
                f"| {r['id'].upper()} | {old['comparison_name']} {old['comparison']:.4f} "
                f"| {r['comparison_name']} {r['comparison']:.4f} |"
            )
    lines += [
        "", "## Reading the evidence", "",
        "T24 averages eight per-protein correlations. T25 and T28 average matching "
        "accuracy over equally sized groups of four. T26 and T30 average rank correlations "
        "for each page and target. T27 takes the square root of the mean squared error "
        "over 32 equal pages. T29 divides total squared error by the summed errors of "
        "the development mean, then subtracts this ratio from one.", "",
        "T31 uses the open LFCT U87 evaluation. Each pair contains exactly one track "
        "that branches within an hour. The evidence also contains field numbers, binary "
        "outcomes and estimates for track A. T32 gives absolute errors in percentage "
        "points. T33 gives credit per public pair identifier.", "",
        "The handbook records the original research file paths for provenance. "
        "Use the links here for the public evidence. The 212 supplementary rows "
        "and the 87 RNA velocity comparisons include repeated cases and overlapping "
        "experiments. The verifier recomputes the primary scores from saved outputs.", "",
        "## Inputs and evaluation scope", "",
    ]
    for r in rows:
        lines += [f"### {r['id'].upper()} · {r['title']}", "", r["description"], "",
                  r["limit"], "", f"[Source]({r['source']})", ""]
    return "\n".join(lines)


def render():
    rows = catalog()
    handbook = catalog(edition="handbook")
    if not rows or len(set(r["id"] for r in rows)) != len(rows):
        raise ValueError("Expected one release record per task")
    pieces = {}
    for row in rows:
        task = row["id"]
        body = (DATA / "evidence" / (task + ".json")).read_bytes()
        if sha256(body).hexdigest() != row["evidence_sha256"]:
            raise ValueError("Review evidence changes in " + task)
        pieces[task] = json.loads(body)
    fp = io.StringIO()
    writer = csv.DictWriter(fp, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    yield SITE / "results.csv", fp.getvalue()
    for row in handbook:
        body = (DATA / "evidence" / row["evidence_file"]).read_bytes()
        if sha256(body).hexdigest() != row["evidence_sha256"]:
            raise ValueError("Review handbook evidence for " + row["id"])
    fp = io.StringIO()
    writer = csv.DictWriter(fp, fieldnames=list(handbook[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(handbook)
    yield SITE / "results-33.csv", fp.getvalue()
    yield ROOT / "reports" / "HANDBOOK.md", handbook_table(handbook)
    js = "// Generated by scripts/sync_results.py from the release catalog.\n"
    for name, entries in [("RESULTS", rows), ("LAYERS", pieces["t14"]), ("HANDBOOK", handbook)]:
        js += f"window.L2B_{name} = {json.dumps(entries, allow_nan=False)};\n"
    yield SITE / "assets" / "results.js", js
    md = [
        "# First edition · 23 task comparisons", "",
        "For the current study, see the [38 task inputs](../docs/inputs/) and "
        "[paired scores](../docs/results-38.csv).", "",
        "[Expanded handbook](HANDBOOK.md) · "
        "[Full precision CSV](../docs/results.csv) · [Methods](METHODS.md) · "
        "[Sources](../SOURCES.md)", "",
        "Each row shows one selected evaluation and a comparison on the same cases. "
        "The arrow marks the preferred direction. Metrics, supervision and sampling units "
        "differ across rows. An input ablation compares two versions of the same reader.", "",
        "Run " + chr(96) + "llm2bio verify" + chr(96) + " to recompute the numbers. "
        "The task link opens a portable example. The two scores link to their shared evidence.", "",
        "| Task | Evaluation sample | Metric | Model | Comparison | Compared with |",
        "| :--- | :--- | :--- | ---: | ---: | :--- |",
    ]
    for r in rows:
        key = r["id"]
        pair = f"../src/llm2bio/data/evidence/{key}.json"
        arrow = "↑" if r["direction"] == "higher" else "↓"
        md.append(
            f"| [{key.upper()}](../benchmarks/{key}) {r['title']} | {r['sample']} | "
            f"{r['metric']} {arrow} | [{r['model']:.4f}]({pair}) | "
            f"[{r['comparison']:.4f}]({pair}) | {r['comparison_name']} ({r['comparison_type']}) |"
        )
    md += ["", "## Interpreting close scores", "",
           "In T06 the model and the centroid classifier misclassified the same cell. T15 scores "
           "two pairing decisions. In T18 the model scored 0.00011653 higher on internal regions "
           "and interpolation scored higher on whole-brain overlap. In T19 mean distance was "
           "0.2842 for the model and 0.2839 for the endpoint mean.",
           "", "## Evaluation notes", ""]
    for r in rows:
        md += [f"### {r['id'].upper()} · {r['title']}", "",
               r["description"], "",
               r["limit"], "",
               f"[Related source]({r['source']}) · [Score contributions]"
               f"(../src/llm2bio/data/evidence/{r['id']}.json)", ""]
    yield ROOT / "reports" / "RESULTS.md", "\n".join(md)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Report changes without writing files")
    args = parser.parse_args()
    stale = []
    for path, text in render():
        data = text.encode("utf-8")
        if args.check:
            if not path.is_file() or path.read_bytes() != data:
                stale.append(str(path.relative_to(ROOT)))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    if stale:
        parser.error("Stale generated outputs: " + ", ".join(stale))
    print("Results table, CSV and web data are in sync.")


if __name__ == "__main__":
    main()
