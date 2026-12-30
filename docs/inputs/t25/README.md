# T25 · RNA–protein matching

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t25) · [Data source](https://www.10xgenomics.com/datasets/5-k-peripheral-blood-mononuclear-cells-pbm-cs-from-a-healthy-donor-with-cell-surface-proteins-next-gem-3-1-standard-3-1-0) · [Attribution](../../../SOURCES.md)

**Which antibody profile belongs to the same cell as each RNA profile?**

10x PBMCs, 24 groups · Table · Four quartets of cells

## Shuffled RNA and antibody rows

1. **Prepare the data.** Round ten times log1p RNA counts per 10,000 UMI. Center log1p ADT within each cell across 29 antibodies. Standardize each protein with the reference library and multiply by ten.
2. **Build the input.** Give four RNA rows numbered 1–4 and the corresponding eight-protein profiles in shuffled order A–D. Keep RNA library sizes. Supply no worked pairs.
3. **Request a prediction.** Return one permutation of A–D per quartet. Position i identifies the antibody profile for RNA row i.
4. **Score the output.** Use the shared cell barcodes as the key. Compute the fraction of cells matched correctly in 24 quartets. Random permutations average 0.2500.

## Try the example

Send [prompt.txt](prompt.txt). Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **2,458 text tokens** using `o200k_base`. The archived text for this example contains 3,104. Both counts exclude images and chat formatting.

**Query table excerpt** · The full table is in the prompt.

| row | UMI | CD3D | CD3E | CD3G | CD4 | CD8A |
|---|---|---|---|---|---|---|
| 1 | 4976 | 27 | 11 | 20 | 0 | 0 |
| 2 | 12268 | 14 | 19 | 12 | 0 | 0 |
| 3 | 4556 | 0 | 0 | 0 | 0 | 0 |
| 4 | 3692 | 0 | 0 | 0 | 0 | 0 |

<details>
<summary>Reveal the recorded model response</summary>

Quartet G01 · `G01,ACDB`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
id,order
G01,ACDB
G02,ACBD
G03,ADCB
G04,ADCB
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Match accuracy ↑ | Value |
|:---|---:|
| Generalist model | 0.77083333 |
| Ridge matching | 0.77083333 |

Supervised reference model, also 74 of 96.

Every RNA row has exactly one partner among the four candidates.

Selected retrospectively from 2 eligible conditions for this endpoint.

Run `llm2bio verify t25 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[MaxFuse](https://doi.org/10.1038/s41587-023-01935-0) · Not run, adaptation needed

MaxFuse matches cells across modalities using neighborhood information. Here each RNA row has just four possible protein profiles.

[Score evidence](../../../src/llm2bio/data/evidence/handbook-t25.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=27)
