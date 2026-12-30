"""Package one example without the historical response or scoring evidence."""
import argparse
from pathlib import Path
from zipfile import ZipFile, ZipInfo

from sync_inputs import input_files, selected_catalog


def main():
    choices = {r["id"]: r for r in selected_catalog()}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=choices, type=str.lower)
    parser.add_argument("--out", type=Path, help="Directory to receive the ZIP")
    args = parser.parse_args()
    output_dir = args.out or Path.cwd()
    output_dir.mkdir(parents=True, exist_ok=True)
    name = output_dir / f"LLM2Bio-{args.task.upper()}-input.zip"
    payload = list(input_files(choices[args.task]))
    try:
        with ZipFile(name, "x") as archive:
            for filename, data in payload:
                archive.writestr(ZipInfo(filename), data)
    except FileExistsError:
        parser.error(f"{name} already exists. Choose another directory with --out.")
    print(f"{name} · one prompt and {len(payload) - 1} images")


if __name__ == "__main__":
    main()
