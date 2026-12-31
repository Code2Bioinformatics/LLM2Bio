"""Verify the paired scores, then publish the results table and web data."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean
import sys

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "docs"
EVIDENCE = ROOT / "src" / "llm2bio" / "data" / "evidence"
PROOF = "../src/llm2bio/data/evidence"
sys.path.insert(0, str(ROOT / "src"))
from llm2bio import catalog, tasks
from llm2bio.selected import verify_selected

# The slope chart compares two inputs to the same reader. The task table
# compares that reader with a fitted logistic classifier on the same spots.
LAYERS_SHA256 = "c8c153d09eff1eff974373ad11384f497df5bfedf2b75fa1a4baa99b3efd2b64"
WEB_FIELDS = (
    "id", "title", "sample", "metric", "direction", "model", "comparison",
    "comparison_name", "model_input",
)


def layer_scores(row):
    raw = (EVIDENCE / "t14.json").read_bytes()
    if sha256(raw).hexdigest() != LAYERS_SHA256:
        raise ValueError("Check the T14 input comparison before publishing")
    layers = json.loads(raw)
    paired = json.loads((EVIDENCE / row["evidence_file"]).read_bytes())
    if layers["model"] != paired["model"] or len(layers["comparison"]) != row["units"]:
        raise ValueError("The T14 chart and results table must cover the same sections")
    return layers


def results_table(rows, layers):
    by_id = {r["id"]: r for r in rows}
    local = mean(layers["comparison"])
    cortex = by_id["t14"]
    gains = sum(b > a for a, b in zip(layers["comparison"], layers["model"], strict=True))
    lines = [
        f"# Results across {len(rows)} biological tasks", "",
        "[Model inputs](../docs/inputs/) · [Full-precision scores](../docs/results-38.csv) · "
        "[Methods](METHODS.md) · [Data sources](../SOURCES.md)", "",
        "## What does a map add?", "",
        "Where do 192 spots in human brain tissue fall across six cortical layers and the underlying white matter? "
        "We gave the model a table of local RNA measurements, then paired the same table "
        "with a map of gene expression across the section. We withheld the layer labels. "
        f"With the map, the model improved on [{gains} of {cortex['units']} sections]({PROOF}/t14.json). "
        f"Mean macro F1 rose from **{local:.4f}** to **{cortex['model']:.4f}**.", "",
        "The table answers a related question for T14. How well did a logistic classifier "
        "perform with local measurements alone? It scored "
        f"{cortex['comparison']:.4f} on the same spots.", "",
        "## Task scores", "",
        "Open a task ID for the input, evaluation design and data source. Each number links to "
        "the evidence used to compute it. The arrow shows whether higher (↑) or lower (↓) "
        "values indicate better performance.", "",
        "Both methods in a row address the same cases. Their inputs and training data can differ. "
        "In T10, scVelo used RNA measurements from the cells on the page. The generalist used "
        "spliced RNA and a coexpression atlas. In T31, the generalist received microscopy images and motion "
        "histories, while logistic regression used motion alone. The [methods](METHODS.md) "
        "explain how the study summarizes experiments with multiple representations.", "",
        "| Task and sample | Model input | Metric | Model | Comparison | Comparison method |",
        "|:---|:---|:---|---:|---:|:---|",
    ]
    for row in rows:
        key = row["id"]
        arrow = {"higher": "↑", "lower": "↓"}[row["direction"]]
        model = row["evidence_file"]
        comparison = row.get("comparison_file") or model
        lines.append(
            f"| [{key.upper()}](../docs/inputs/{key}/) {row['title']}<br>{row['sample']} "
            f"| {row['model_input']} | {row['metric']} {arrow} "
            f"| [{row['model']:.4f}]({PROOF}/{model}) "
            f"| [{row['comparison']:.4f}]({PROOF}/{comparison}) | {row['comparison_name']} |"
        )
    lines += [
        "", "## Recompute the scores", "",
        "After [installing the package](../README.md), run the first command for every task "
        "or the second for a single task.", "",
        "```bash", "llm2bio verify", "llm2bio verify t14", "```", "",
        "The verifier checks file hashes and recomputes both scores from saved predictions "
        "or group contributions. It runs offline. When both scores link to the same file, "
        "that file contains both sets of contributions. When the links differ, the verifier "
        "reads the model and comparison separately.", "",
        "The table rounds scores to four decimal places. In T36, for example, the model "
        "correctly identified which orientation gave the larger PD-L1 × PD-1 product at "
        "100 of 128 tissue boundaries. Seurat identified 98. The [CSV](../docs/results-38.csv) preserves the "
        "unrounded values.", "",
    ]
    return "\n".join(lines)


def render():
    rows = catalog()
    if [r["id"] for r in rows] != [f"t{i:02}" for i in range(1, len(rows) + 1)]:
        raise ValueError("Expected consecutive public task IDs in display order")
    recipes = set(tasks)
    scores = []
    for row in rows:
        verify_selected(row)
        scores.append({**{k: row[k] for k in WEB_FIELDS}, "recipe": row["id"] in recipes})
    layers = layer_scores(next(r for r in rows if r["id"] == "t14"))
    js = "// Generated by scripts/sync_results.py from the verified study catalog.\n"
    for name, entries in [("RESULTS", scores), ("LAYERS", layers)]:
        payload = json.dumps(entries, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        js += f"window.L2B_{name} = " + payload.replace("<", "\\u003c") + ";\n"
    yield SITE / "assets" / "results.js", js
    yield ROOT / "reports" / "RESULTS.md", results_table(rows, layers)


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
    print("Paired scores, results table and web data agree.")


if __name__ == "__main__":
    main()
