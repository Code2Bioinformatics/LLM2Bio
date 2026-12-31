"""Package only the English prompts and input images for one task or all tasks."""
import argparse
from pathlib import Path
from zipfile import ZipFile, ZipInfo

from sync_inputs import input_files, selected_catalog
from llm2bio import canonical_id


def main():
    choices = {r["id"]: r for r in selected_catalog()}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=[*choices, "all"], type=canonical_id)
    parser.add_argument("--out", type=Path, help="Directory to receive the ZIP")
    args = parser.parse_args()
    output_dir = args.out or Path.cwd()
    output_dir.mkdir(parents=True, exist_ok=True)
    if args.task == "all":
        name = output_dir / f"LLM2Bio-{len(choices)}-Input-Examples.zip"
        payload = [(f"{key}/{file}", data) for key, row in choices.items()
                   for file, data in input_files(row)]
        prompts = len(choices)
    else:
        name = output_dir / f"LLM2Bio-{args.task.upper()}-input.zip"
        payload = list(input_files(choices[args.task]))
        prompts = 1
    try:
        with ZipFile(name, "x") as archive:
            for filename, data in payload:
                # Match the browser ZIP byte for byte, regardless of the host OS.
                info = ZipInfo(filename)
                info.create_system = 3
                info.external_attr = 0o600 << 16
                archive.writestr(info, data)
    except FileExistsError:
        parser.error(f"{name} already exists. Choose another directory with --out.")
    print(f"{name} · {prompts} prompt file(s) and {len(payload) - prompts} images")


if __name__ == "__main__":
    main()
