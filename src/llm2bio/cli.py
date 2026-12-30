"""Command-line tools. Reader inputs, predictions and evaluation labels stay separate."""

import argparse
import json
from pathlib import Path
import sys

from .registry import tasks
from .results import catalog, verify


def _unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate keys in JSON object")
    return obj


def _invalid(value):
    raise ValueError(f"Invalid JSON number {value}")


def load(path):
    text = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8-sig")
    data = json.loads(text, object_pairs_hook=_unique, parse_constant=_invalid)
    if type(data) is not dict:
        raise ValueError("Expected a JSON object")
    json.dumps(data, allow_nan=False)
    return data


def main(argv=None):
    parser = argparse.ArgumentParser(prog="llm2bio", description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="List installed synthetic task recipes")
    for name in ("results", "verify"):
        p = sub.add_parser(name, help="Read the catalog" if name == "results"
                           else "Recompute paired headline scores")
        p.add_argument("task", nargs="?")
        p.add_argument("--edition", choices=("paper", "handbook", "selected"), default="paper",
                       help="Use selected for the current 38 tasks, handbook for the earlier 33 or paper for the original 23 (default)")
    p = sub.add_parser("inputs", help="List the 38 current input formats or describe one task")
    p.add_argument("task", nargs="?")
    for name, help_text in (
        ("example", "Print a synthetic case including the held-out key"),
        ("demo", "Run the example and baseline with no model calls"),
        ("prepare", "Format a JSON data object as a reader question"),
        ("baseline", "Compute a local comparison from a JSON data object"),
        ("score", "Score a reader answer against a separate reference file"),
    ):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("task")
        if name in ("prepare", "baseline"):
            p.add_argument("data", help="Data JSON, or - for stdin")
        if name == "score":
            p.add_argument("reference")
            p.add_argument("prediction")
    args = parser.parse_args(argv)
    try:
        if args.cmd == "list":
            names = {x["id"]: x["title"] for x in catalog()}
            for key in tasks:
                print(f"{key.upper()}  {names.get(key, 'Local task')}")
            return 0
        if args.cmd == "inputs":
            entries = catalog(edition="selected")
            if not args.task:
                for r in entries:
                    print(f"{r['id'].upper()}  {r['title']}  /  {r['model_input']}")
                return 0
            result = next((r for r in entries if r["id"] == args.task.lower()), None)
            if result is None:
                raise ValueError("No matching input. Run llm2bio inputs for the full index.")
        elif args.cmd == "results":
            result = [r for r in catalog(edition=args.edition)
                      if not args.task or r["id"] == args.task.lower()]
            if not result:
                raise ValueError("No result in this edition. Run llm2bio inputs for the current tasks.")
        elif args.cmd == "verify":
            result = verify(args.task, edition=args.edition)
            for row in result:
                print(f"{row['id'].upper()}  OK  model {row['model']:.8f}  "
                      f"comparison {row['comparison']:.8f}")
            print(f"Verified {len(result)} paired endpoints.")
            return 0
        else:
            recipe = tasks.get(args.task)
            if args.cmd == "example":
                result = recipe.example()
            elif args.cmd == "demo":
                result = recipe.dry_run()
            elif args.cmd == "score":
                if args.prediction == args.reference:
                    raise ValueError("Use distinct files for reference and prediction")
                result = recipe.score(load(args.reference), load(args.prediction))
            else:
                result = getattr(recipe, args.cmd)(load(args.data))
        print(json.dumps(result, indent=2, allow_nan=False))
    except (KeyError, OSError, TypeError, ValueError, IndexError, ArithmeticError) as exc:
        parser.error(str(exc))
    return 0
