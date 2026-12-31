"""Build the English example folders, index, CSVs and offline browser data."""
from __future__ import annotations

import argparse
from collections import Counter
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
EVIDENCE = "src/llm2bio/data/evidence/"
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
    n = len(p["images"])
    arrow = "↑" if r["direction"] == "higher" else "↓"
    proof = "../../../" + EVIDENCE
    head = [
        f"# {code.upper()} · {r['title']}", "",
        f"[All tasks](../) · [Interactive example]({SITE}#input-{code}) · "
        f"[Data source]({r['source']}) · [Attribution](../../../SOURCES.md)", "",
        f"**{r['question']}**", "",
        "| Input format | Example | Full evaluation |", "|:---|:---|:---|",
        f"| {r['mode']} | {r['packet_unit']} | {r['sample']} |", "",
        f"## {r['model_input']}", "",
        f"1. **Prepare the data.** {r['prepare']}",
        f"2. **Build the input.** {r['display']}",
        f"3. **Request a prediction.** {r['answer']}",
        f"4. **Score the output.** {r['decode']}", "",
        "## Try the English example", "",
    ]
    send = " and the numbered images in file order" if n > 1 else (" and the image" if n else "")
    head += [
        f"Send [prompt.txt](prompt.txt){send}. Keep the response and evaluation files separate. "
        f"Run `python scripts/pack_input.py {code}` from the repository root to package the input.", "",
        f"**{p['english_tokens']:,} text tokens** in the English prompt "
        "(`o200k_base`, excluding images and chat formatting).", "",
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
        "<details>", "<summary>See the model response from the study</summary>", "",
        f"{r['example_scope']} · `{r['example_response']}`", "",
        "The response comes from the research session. We [adapted the instructions](../) "
        "for the English example.", "",
        "```text", response.rstrip(), "```", "", "[Plain text](response.txt)", "", "</details>", "",
        "## Full evaluation", "",
        f"| Method | {r['metric']} {arrow} |", "|:---|---:|",
        f"| Generalist model | {r['model_display']} |",
        f"| {r['comparison_name']} | {r['comparison_display']} |", "",
        r["control"], "", r["limit"], "",
        f"Run `llm2bio verify {code}` to recompute both scores from the saved evidence. "
        "See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.", "",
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
    links.extend(["[Full-precision scores](../../results-38.csv)", f"[Guide PDF]({SITE}{GUIDE}#page={r['guide_page']})"])
    return "\n".join(head + [" · ".join(links), ""])


def guide_index(rows):
    modes = Counter(r["mode"] for r in rows)
    conditions = sum(r["selection_count"] for r in rows)
    multiple = sum(r["selection_count"] > 1 for r in rows)
    lines = [
        f"# Task tokenization for {len(rows)} biological questions", "",
        f"[Browse all formats]({SITE}#inputs) · [Illustrated guide]({SITE}{GUIDE}) "
        "· [All input descriptions](../task-tokenization.csv) · [All results](../results-38.csv)", "",
        "**What can a generalist model infer from biological measurements? How does the way "
        "we present them shape its answers?** A cell can appear as a row of gene expression "
        "values, a point in a tissue map or a series of microscopy frames. Each view reveals "
        "different evidence about its identity, location or future behavior.", "",
        "We call the conversion of a biological question into model inputs and a scorable answer "
        "**task tokenization**. Each task page shows what the model saw, what we held back for "
        "evaluation and how we interpreted its answer.", "",
        "## How we present biological data matters", "",
        "In [T06](t06/) we hid the hormone genes *INS*, *GCG*, *SST* and *PPY* in 96 pancreatic "
        "islet cells. The model recognized **53 of 96** cells from the 20 most abundant remaining "
        "transcripts and **95 of 96** from a panel of 32 markers. The two views changed the genes, "
        "the panel size and the way expression was encoded.", "",
        "Three other tasks illustrate different ways to change the input.", "",
        "| Study | What changed | Question |", "|:---|:---|:---|",
        "| [T28](t28/) | The same values appear as numbers, traces and sign strips. "
        "| Can visual cues help match expression signatures across cell types? |",
        "| [T14](t14/) | A tissue map places local RNA values in their cortical context. "
        "| Does the surrounding tissue help identify a spot’s layer? |",
        "| [T31](t31/) | Microscopy images accompany motion histories. "
        "| Can the model anticipate which of two cell tracks will branch? |", "",
        "## Try a task", "",
        f"Each folder includes written instructions. {modes['Image + table']} examples combine images and tables, "
        f"{modes['Image']} use images and {modes['Table']} use tables. Values embedded in a figure "
        "count as part of the image.", "",
        f"Use the [interactive directory]({SITE}#inputs) to filter examples by format, "
        "or run these commands from the repository root to create local ZIP files. "
        "The first packages T12 and the second packages all tasks. Both ZIP files contain "
        "prompts and input images only.", "",
        "```bash", "python scripts/pack_input.py t12", "python scripts/pack_input.py all", "```", "",
        "| ID | Biological question | Representation | PNGs | Text tokens |", "|:---|:---|:---|---:|---:|",
    ]
    for r in rows:
        k, p = r["id"], r["packet"]
        lines.append(f"| [{k.upper()}]({k}/) | {r['question']} | "
                     f"[{r['model_input']}]({SITE}#input-{k}) | {len(p['images'])} | {p['english_tokens']:,} |")
    lines += [
        "", "## From examples to study scores", "",
        "Each example illustrates one input. The [results table](../results-38.csv) pairs the "
        "model and comparison scores over the full evaluation for each task. "
        f"The study register covers {conditions} conditions, with more than one condition for "
        f"{multiple} tasks. The [methods](../../reports/METHODS.md) describe how these comparisons "
        "inform the task summaries and where the model and comparator used different information.", "",
        "## Reusing the inputs", "",
        "The input files are portable English editions of the research examples. We translated "
        "instructions where needed, removed local paths and execution instructions, and renamed "
        "the images. Numerical observations and image pixels are preserved. A few grouped "
        "sessions are represented by one page. Responses were recorded during the original "
        "experiments and are stored separately from the prompts.", "",
        "Token counts use `o200k_base` on the English prompt file. The CSV also records the sum "
        "over the corresponding original text files. Images, chat wrappers, shared instructions "
        "outside those files, reasoning and responses are excluded. These figures describe "
        "the length of the prompt text. Image costs depend on the model and detail settings.", "",
        "Use the [source credits](../../SOURCES.md) for dataset terms and provenance. "
        "The [machine-readable catalog](../../src/llm2bio/data/selected.json) includes "
        "file hashes, image sizes and the mapping between task numbers and source evidence IDs.", "",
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
    if [r["id"] for r in entries] != [f"t{i:02}" for i in range(1, len(entries) + 1)]:
        raise ValueError("The task order must match the numbered pages in the input guide.")
    main, examples, records = [], {}, []
    evidence_url = REPO + "blob/main/" + EVIDENCE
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
            recorded_conditions=r["selection_count"], methods=REPO + "blob/main/reports/METHODS.md",
            evidence=evidence_url + r["evidence_file"],
            comparison_evidence=evidence_url + (r.get("comparison_file") or r["evidence_file"]),
        ))
        yield folder / "README.md", folder_page(r, response)
    yield DOCS / "inputs" / "README.md", guide_index(main)
    yield DOCS / "task-index.csv", csv_text("task title topic question availability link example", records)
    yield DOCS / "results-38.csv", csv_text(
        "task title sample metric direction model comparison comparison_name comparison_type "
        "control limit model_input recorded_conditions source link example evidence comparison_evidence methods",
        records)
    yield DOCS / "task-tokenization.csv", csv_text(
        "task title topic question sample mode model_input packet_unit prepare display answer decode "
        "limit png_files image_sizes english_text_tokens archived_text_tokens metric direction model "
        "comparison comparison_name control recorded_conditions source reference_method paper "
        "reference_status reference_gap example files evidence comparison_evidence methods", records)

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
    # Validate all prompts, images and responses before updating any generated page.
    for path, content in list(outputs()):
        if args.check:
            if not path.is_file() or path.read_bytes() != content.encode():
                stale.append(str(path.relative_to(ROOT)))
        elif not path.is_file() or path.read_bytes() != content.encode():
            path.write_bytes(content.encode())
    if stale:
        raise SystemExit("Generated files differ. Run scripts/sync_inputs.py\n" + "\n".join(stale))
    print("Input examples, checksums, tables and website data agree.")


if __name__ == "__main__":
    main()
