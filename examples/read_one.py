"""Write a synthetic question and a separate answer key for a local dry run."""

import argparse
import json
from pathlib import Path

from llm2bio import tasks


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", help="Example: t14")
    parser.add_argument("output", type=Path, help="New output directory")
    args = parser.parse_args()
    recipe = tasks.get(args.task)
    case = recipe.example()
    question = recipe.prepare(case["data"])
    args.output.mkdir(parents=True, exist_ok=False)
    for name, obj in [("question", question), ("example_answer", case["prediction"]),
                      ("reference", case["reference"]), ("data", case["data"])]:
        (args.output / f"{name}.json").write_text(
            json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf-8"
        )
    print("Only question.json belongs in a reader request.")
    print("The example answer is synthetic. No model was called.")


if __name__ == "__main__":
    main()
