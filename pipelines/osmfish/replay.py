"""Recompute the T21 and T22 comparisons with 29 guides and 302 reference cells."""

from importlib.resources import files
import json
from math import isclose
from statistics import mean

from llm2bio import catalog, verify
from llm2bio.metrics import reduce_group


TARGETS = ("Gad2", "Aldoc", "Plp1", "Tbr1")
EVIDENCE = files("llm2bio").joinpath("data", "evidence")


def replay(task):
    """Match the model's target order to the blocked controls' alphabetical order."""
    if task not in ("t21", "t22"):
        raise ValueError("Choose t21 for allocation or t22 for detection")
    verified, = verify(task)
    row = next(item for item in catalog() if item["id"] == task)
    case = json.loads(EVIDENCE.joinpath(row["evidence_file"]).read_bytes())
    baseline = json.loads(EVIDENCE.joinpath(row["comparison_file"]).read_bytes())

    # The model groups follow the prompt. The baseline file lists Aldoc before Gad2.
    # Pairing by row would preserve both averages but assign the wrong gene scores.
    by_gene = dict(zip(sorted(TARGETS), baseline["comparison"], strict=True))
    scores = {}
    for gene, group in zip(TARGETS, case["groups"], strict=True):
        scores[gene] = {
            "model": reduce_group(case["aggregation"], group["model"], group["target"]),
            "comparison": by_gene[gene],
        }
    for key in ("model", "comparison"):
        value = mean(score[key] for score in scores.values())
        if not isclose(value, verified[key], abs_tol=1e-12, rel_tol=0):
            raise ValueError(f"{task} gene mean differs from the verified {key} score")
    return row, scores


if __name__ == "__main__":
    print("osmFISH | 29 guide counts, guide maps and summaries from 302 reference cells")
    for task in ("t21", "t22"):
        row, scores = replay(task)
        print(f"\n{task.upper()} | {row['metric']} | {row['sample']}")
        print(f"{'Gene':<8} {'Model':>12} {row['comparison_name']:>18}")
        for gene, pair in scores.items():
            print(f"{gene:<8} {pair['model']:12.8f} {pair['comparison']:18.8f}")
        print(f"{'Mean':<8} {mean(p['model'] for p in scores.values()):12.8f} "
              f"{mean(p['comparison'] for p in scores.values()):18.8f}")
