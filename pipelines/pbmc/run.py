"""Estimate T23 blood-cell mixtures and test the T06 extension to immune cells."""
import argparse
import csv
import json
import os
from pathlib import Path
import sys

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
import scipy
import sklearn

from controls import mix_controls, single_controls
from metrics import BOOTSTRAP_SEED, NREP, score_mixtures, score_singles
from pages import load_answers, write_pages
from rebuild import CODES, DESIGN_SHA, SEED, SPLIT_SHA, archives, digest, file_hash, prepare


def get_args():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--source", type=Path, help="Directory containing the four local archives")
    source.add_argument("--download", action="store_true",
                        help="Explicitly download the four archives from 10x to OUT/raw")
    parser.add_argument("--out", required=True, type=Path,
                        help="New or empty output directory outside the repository")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--prepare-only", action="store_true",
                      help="Create English prompts without loading answers or generating scores")
    mode.add_argument("--answers", type=Path,
                      help="Custom JSON file or directory of answer pages (default: archived answers)")
    return parser, parser.parse_args()


def output_directory(path):
    path = path.expanduser().resolve()
    script = Path(__file__).resolve()
    root = script.parents[2] if script.parent.parent.name == "pipelines" else script.parent
    if path.is_relative_to(root):
        raise ValueError("Choose an output directory outside the repository")
    if path.exists() and (not path.is_dir() or any(path.iterdir())):
        raise ValueError("Choose a new or empty output directory")
    path.mkdir(parents=True, exist_ok=True)
    return path


def evaluate(data, answers):
    groups, means = data["groups"], data["means"]
    single = single_controls(data["singles"], groups, means, data["reference"])
    if "S" in answers:
        single["S"] = np.eye(4)[[CODES.index(v) for v in answers["S"]]]
    mix, diagnostics = mix_controls(data["mx"], data["n"], groups, means)
    calls = {key: np.array(answers[key], float) for key in ("R", "P") if key in answers}
    results = score_singles(single, data["ys"], data["singles"])
    results.update(score_mixtures({**calls, **mix}, data["ym"], data["n"], data["alpha"]))
    results["solver_checks"] = diagnostics
    return results


def write_results(folder, tables):
    folder.mkdir()
    for name, rows in tables.items():
        with (folder / (name + ".csv")).open("w", encoding="utf-8", newline="") as fp:
            writer = csv.DictWriter(fp, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    for task, key, metric in (("T23 mixtures", "mix_summary", "rmse"),
                              ("T06 immune-cell extension", "S_summary", "macro_f1")):
        print(f"{task} {metric}")
        for row in tables[key]:
            if row["subset"] == "all":
                print(f"  {row['method']:<20} {row[metric]:.8f}")


def run(args):
    answers = None if args.prepare_only else load_answers(
        args.answers.expanduser() if args.answers else None)
    out = output_directory(args.out)
    source = out / "raw" if args.download else args.source.expanduser()
    paths, sources = archives(source, args.download)
    data = prepare(paths)
    print("Verified disjoint reference cells, single cells and mixtures, and ten design arrays.")
    keys = ("genes", "groups", "order", "singles", "mx", "n", "means")
    write_pages(out / "prompts", **{key: data[key] for key in keys})
    manifest = dict(
        sources=sources, split_seed=SEED, split_sha256=SPLIT_SHA, design_sha256=DESIGN_SHA,
        prompts="English adaptations of the Chinese prompts",
        analyses={"T23": "Mixture fractions", "T06 extension": "Immune-cell identification"},
        answers="none", versions=dict(python=sys.version.split()[0], numpy=np.__version__,
                                      scipy=scipy.__version__, sklearn=sklearn.__version__),
    )
    if answers is not None:
        label = "custom" if args.answers else "archived"
        print(f"Scoring {label} predictions for {', '.join(sorted(answers))}")
        manifest.update(answers=label, answers_sha256=digest(answers),
                        conditions=sorted(answers), bootstrap_seed=BOOTSTRAP_SEED,
                        bootstrap_replicates=NREP)
        write_results(out / "scores", evaluate(data, answers))
    manifest["files"] = {
        p.relative_to(out).as_posix(): file_hash(p)
        for folder in ("prompts", "scores")
        for p in sorted((out / folder).rglob("*")) if p.is_file()
    }
    (out / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote results to {out}")


if __name__ == "__main__":
    parser, args = get_args()
    try:
        run(args)
    except (ArithmeticError, OSError, ValueError) as exc:
        parser.error(str(exc))
