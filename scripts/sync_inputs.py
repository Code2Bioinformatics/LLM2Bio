"""Build the English example folders, index, CSVs and offline browser data."""
from __future__ import annotations

import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SITE = "https://code2bioinformatics.github.io/LLM2Bio/"
REPO = "https://github.com/Code2Bioinformatics/LLM2Bio/"
GUIDE = "LLM2Bio-Task-Tokenization.pdf"
sys.path.insert(0, str(ROOT / "src"))
from llm2bio.selected import selected_catalog


def checked(folder, file, digest):
    data = (folder / file).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"{folder.name}/{file} changed. Check its source and checksum.")
    return data


def input_files(row):
    """Only material to show a reader, in presentation order."""
    folder = DOCS / "inputs" / row["id"]
    meta = row["packet"]
    yield "prompt.txt", checked(folder, "prompt.txt", meta["prompt_sha256"])
    for j, image in enumerate(meta["images"], 1):
        name = f"{j:02}.png"
        data = checked(folder, name, image["sha256"])
        if not data.startswith(b"\x89PNG\r\n\x1a\n") or struct.unpack(
            ">II", data[16:24]
        ) != (image["width"], image["height"]):
            raise ValueError(f"Incorrect image dimensions in {folder.name}/{name}")
        yield name, data


def table_text(lines):
    return ["| " + " | ".join(lines[0]) + " |", "|" + "---|" * len(lines[0])] + [
        "| " + " | ".join(r) + " |" for r in lines[1:]
    ]


def folder_page(row, response):
    r, p = row, row["packet"]
    code = r["id"]
    title = f"T{r['guide_page'] - 2:02}"
    n = len(p["images"])
    arrow = "↑" if r["direction"] == "higher" else "↓"
    proof = "../../../src/llm2bio/data/evidence/"
    head = [
        f"# {title} · {r['title']}", "",
        f"[All 38 tasks](../) · [Interactive example]({SITE}#input-{code}) · "
        f"[Data source]({r['source']}) · [Attribution](../../../SOURCES.md)", "",
        f"**{r['question']}**", "",
        f"{r['sample']} · {r['mode']} · {r['packet_unit']}", "",
        f"## {r['model_input']}", "",
        f"1. **Prepare the data.** {r['prepare']}",
        f"2. **Build the input.** {r['display']}",
        f"3. **Request a prediction.** {r['answer']}",
        f"4. **Score the output.** {r['decode']}", "",
        "## Try the example", "",
    ]
    if code.upper() != title:
        head[1:1] = ["", f"Gallery {title} corresponds to study {code.upper()} in the manuscript and data files."]
    send = " and the numbered images below in file order" if n else ""
    head += [
        f"Send [prompt.txt](prompt.txt){send}. Keep the recorded answer and "
        "evaluation files separate. The website offers the same input as a ZIP file.", "",
        f"The English prompt contains **{p['english_tokens']:,} text tokens** "
        f"using `o200k_base`. The archived text for this example contains "
        f"{p['historical_text_tokens']:,}. Both counts exclude images and chat formatting.", ""
    ]
    if p.get("note"):
        head += [p["note"], ""]
    if n:
        idx = p["preview"]
        label = p["images"][idx - 1]["label"]
        head += [f"[![{label}]({idx:02}.png)]({idx:02}.png)", "",
                 f"*Preview of {idx:02}.png · {label}*", "",
                 "| File | Content | Pixels |", "|:---|:---|---:|"]
        for j, im in enumerate(p["images"], 1):
            head.append(f"| [{j:02}.png]({j:02}.png) | {im['label']} | {im['width']} × {im['height']} |")
        head.append("")
    else:
        head += ["**Query table excerpt** · The full table is in the prompt.", ""] + table_text(p["table"]) + [""]
    head += [
        "<details>", "<summary>Reveal the recorded model response</summary>", "",
        f"{r['example_scope']} · `{r['example_response']}`", "",
        "The file below contains the model’s historical answer to this example. "
        "Individual predictions can be wrong.", "",
        "```text", response.rstrip(), "```", "", "[Plain text](response.txt)", "", "</details>", "",
        "## Evaluation across the study", "",
        f"| {r['metric']} {arrow} | Value |", "|:---|---:|",
        f"| Generalist model | {r['model']:.8f} |",
        f"| {r['comparison_name']} | {r['comparison']:.8f} |", "",
        r["control"], "", r["limit"], "", r["selection"], "",
        f"Run `llm2bio verify {code} --edition selected` to recompute both reported "
        "scores from the saved evidence. The example alone covers only the cases in its prompt.", "",
    ]
    links = [f"[Score evidence]({proof}{r['evidence_file']})"]
    if r.get("comparison_file"):
        links.append(f"[Control evidence]({proof}{r['comparison_file']})")
    if r.get("paper"):
        head.extend([
            "### Related published method", "",
            f"[{r['reference_method']}]({r['paper']}) · {r['reference_status']}", "",
            r["reference_gap"], "",
        ])
    if r.get("training_source"):
        links.append(f"[Reference data]({r['training_source']})")
    links.extend([f"[All results](../../results-38.csv)", f"[Guide PDF]({SITE}{GUIDE}#page={r['guide_page']})"])
    return "\n".join(head + [" · ".join(links), ""])


def guide_index(rows):
    lines = [
        "# Task tokenization", "",
        f"[Browse all formats]({SITE}#inputs) · [Illustrated guide]({SITE}{GUIDE}) "
        "· [All input descriptions](../task-tokenization.csv) · [All results](../results-38.csv)", "",
        "Task tokenization is how we turn a biological measurement into a question that a "
        "generalist model can answer. A tissue can become a sequence of anonymous maps. "
        "A cell can become a row of marker values. The format also defines what stays hidden "
        "and how to read the answer.", "",
        "**Choose a task below.** Each folder contains one English prompt, its numbered input "
        "images when needed, and a separate historical response. Each task page explains the "
        "preparation, visible references, output format, metric and comparison. "
        "There are 17 image-and-table examples, 12 image examples and 9 table examples. "
        "Every example includes written instructions. Values printed inside an image count as part of the image.", "",
        "The interactive directory lets you search by task or dataset, filter by format and "
        "download all 38 inputs together. For one example, use its ZIP download in the "
        "example or run the first command below from the repository root. The second builds the full collection.", "",
        "```bash", "python scripts/pack_input.py t12", "python scripts/pack_input.py all", "```", "",
        "| ID | Question | Selected input | PNGs | Text tokens |", "|:---|:---|:---|---:|---:|",
    ]
    for r in rows:
        k, p = r["id"], r["packet"]
        display = f"T{r['guide_page'] - 2:02}"
        lines.append(f"| [{display}]({k}/) | {r['question']} | "
                     f"[{r['model_input']}]({SITE}#input-{display.lower()}) | {len(p['images'])} | {p['english_tokens']:,} |")
    lines += [
        "", "## What the selection means", "",
        "Tasks follow gallery order. The last task, T38, uses study ID T39 in the manuscript and evidence files. We reviewed "
        "143 recorded conditions for 38 endpoints. For T01–T33, "
        "we selected the best recorded value on each original endpoint across 126 eligible "
        "conditions in total. Seventeen designs were retained and sixteen were updated. "
        "The five additional studies use one defined evaluation per question. Repeated "
        "readings of the original T39 panel are averaged. T34 shows the first complete map reading, "
        "with the two later readings reported separately. A tie in T36 favors fewer assays.", "",
        "These choices are retrospective. Different samples, targets, access to reference data "
        "and training procedures limit comparisons. A selected format can still lose to its control. "
        "A score describes the full evaluation for that task. It does not estimate the accuracy of one new prompt.", "",
        "## Reuse and counts", "",
        "The input files are portable English editions of the research examples. We translated "
        "instructions where needed, removed local paths and execution instructions, and renamed "
        "the images. Numerical observations and image pixels are preserved. A few grouped "
        "sessions are represented by one page. Responses were recorded during the original "
        "experiments. They are predictions and may contain errors.", "",
        "Token counts use `o200k_base` on the English prompt file. The CSV also records the sum "
        "over the corresponding original text files. Images, chat wrappers, shared instructions "
        "outside those files, reasoning and responses are excluded. These figures describe "
        "example text length only. Image costs depend on the model and detail settings.", "",
        "Use the [source credits](../../SOURCES.md) for dataset terms and provenance. "
        "The [machine-readable catalog](../../src/llm2bio/data/selected.json) includes "
        "file hashes and image sizes. The [23 executable examples](../../benchmarks/) "
        "and [33-task handbook](../LLM2Bio-33-Task-Handbook.pdf) describe earlier editions.", "",
    ]
    return "\n".join(lines)


def csv_text(keys, rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=keys.split(), extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def outputs():
    entries = selected_catalog()
    main, examples, records = [], {}, []
    for pos, entry in enumerate(entries):
        # Format once for all browsers, including exact halfway values such as 100/128.
        r = dict(entry, guide_page=pos + 3, model_display=format(entry["model"], ".4f"),
                 comparison_display=format(entry["comparison"], ".4f"))
        k = r["id"]
        folder = DOCS / "inputs" / k
        p = r["packet"]
        inputs = dict(input_files(r))
        response = checked(folder, "response.txt", p["response_sha256"]).decode()
        examples[k] = {"prompt": inputs["prompt.txt"].decode(), "response": response}
        main.append(r)
        records.append(dict(
            r, task=k.upper(), png_files=len(p["images"]), english_text_tokens=p["english_tokens"],
            archived_text_tokens=p["historical_text_tokens"], availability="Example and benchmark",
            image_sizes=" | ".join(f"{i['width']}x{i['height']}" for i in p["images"]),
            link=SITE + "#" + k, example=SITE + "#input-" + k, files=REPO + "tree/main/docs/inputs/" + k,
        ))
        yield folder / "README.md", folder_page(r, response)
    yield DOCS / "inputs" / "README.md", guide_index(main)
    yield DOCS / "task-index.csv", csv_text("task title topic question availability link example", records)
    yield DOCS / "results-38.csv", csv_text(
        "task title sample metric direction model comparison comparison_name comparison_type "
        "control limit model_input selection source link example", records)
    yield DOCS / "task-tokenization.csv", csv_text(
        "task title topic question sample mode model_input packet_unit prepare display answer decode "
        "limit png_files image_sizes english_text_tokens archived_text_tokens metric direction model "
        "comparison comparison_name control selection source reference_method paper reference_status reference_gap example files", records)

    def js(obj):
        return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c")

    yield DOCS / "assets" / "inputs.js", (
        "// Generated by scripts/sync_inputs.py\n"
        f"window.L2B_INPUTS={js(main)};\nwindow.L2B_EXAMPLES={js(examples)};\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    stale = []
    for path, content in outputs():
        if args.check:
            if not path.is_file() or path.read_bytes() != content.encode():
                stale.append(str(path.relative_to(ROOT)))
        else:
            path.write_bytes(content.encode())
    if stale:
        raise SystemExit("Generated files differ. Run scripts/sync_inputs.py\n" + "\n".join(stale))
    print("Selected examples, checksums, tables and website data agree.")


if __name__ == "__main__":
    main()
