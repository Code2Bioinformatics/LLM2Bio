"""Rebuild the eight-guide osmFISH ablations and fit the spatial baselines.

Use pipelines/osmfish/replay.py for the T21 and T22 comparisons with 29 guides.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import sys

if __name__ == "__main__":
    for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                     "BLIS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
        os.environ[variable] = "1"

import numpy as np
import scipy
import sklearn


def output_directory(path):
    out = path.expanduser().resolve()
    script = Path(__file__).resolve()
    root = script.parents[2] if script.parent.parent.name == "pipelines" else script.parent
    if out.is_relative_to(root):
        raise ValueError("Choose an output directory outside the repository")
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise ValueError("Choose a new or empty output directory")
    out.mkdir(parents=True, exist_ok=True)
    return out


def write_scores(folder, tables):
    folder.mkdir()
    for name, rows in tables.items():
        with (folder / (name + ".csv")).open("x", encoding="ascii", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    for task, field in [("T21C", "skill"), ("T22", "auc")]:
        print(f"{task} | eight-guide controls and ablations | {field}")
        for row in tables[task + "_summary"]:
            print(f"  {row['method']:<16} {row[field]:.8f}")


def run(args):
    try:
        import h5py
    except ImportError as exc:
        raise ValueError("Install the osmfish extra to read the loom file. "
                         "For the main scores use pipelines/osmfish/replay.py.") from exc
    from metrics import evaluate
    from pages import load_answers, write_pages
    from rebuild import DESIGN_SHA, FILENAME, SEED, SOURCE_SHA, URL, digest, prepare, read_source

    out = output_directory(args.out)
    source = out / "raw" / FILENAME if args.download else args.source.expanduser()
    data = prepare(*read_source(source, args.download))
    print("Eight-guide ablations | 217 bins, 868 locations and 3,495 other positions.")
    print("For the 29-guide comparisons, use python pipelines/osmfish/replay.py")
    answers = None if args.prepare_only else load_answers(
        data["grid"]["total"], args.answers.expanduser() if args.answers else None)
    write_pages(out / "prompts", **data)
    manifest = dict(
        source=URL, source_sha256=SOURCE_SHA, design_sha256=DESIGN_SHA,
        seed=SEED, prompts="English adaptations", answers="none",
        analysis="Eight-guide ablations and spatial controls",
        area_reference_cells=len(data["reference"]["area"]),
        versions=dict(python=sys.version.split()[0], numpy=np.__version__,
                      h5py=h5py.__version__, scipy=scipy.__version__, sklearn=sklearn.__version__),
    )
    if answers is not None:
        label = "custom" if args.answers else "archived"
        print(f"Scoring {label} answers for {', '.join(sorted(answers))}")
        manifest.update(answers=label, answers_sha256=digest(answers), conditions=sorted(answers))
        write_scores(out / "scores", evaluate(data, answers))
    manifest["files"] = {
        path.relative_to(out).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for folder in ("prompts", "scores")
        for path in sorted((out / folder).rglob("*")) if path.is_file()
    }
    (out / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="ascii", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--source", type=Path, help="Local osmFISH loom file or its directory")
    source.add_argument("--download", action="store_true",
                        help="Download the pinned loom from Linnarsson Lab to OUT/raw")
    parser.add_argument("--out", type=Path, required=True,
                        help="New or empty output directory outside the repository")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--prepare-only", action="store_true",
                      help="Write English questions without loading answers or computing scores")
    mode.add_argument("--answers", type=Path,
                      help="Your JSON file or answer directory, replacing recorded predictions")
    try:
        run(parser.parse_args())
    except (ArithmeticError, OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
