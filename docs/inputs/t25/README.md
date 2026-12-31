# T25 · RNA–protein matching

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t25) · [Data source](https://www.10xgenomics.com/datasets/5-k-peripheral-blood-mononuclear-cells-pbm-cs-from-a-healthy-donor-with-cell-surface-proteins-next-gem-3-1-standard-3-1-0) · [Attribution](../../../SOURCES.md)

**Which of four shuffled antibody profiles belongs to each cell’s RNA record?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Table | Four quartets of cells | 10x PBMCs, 24 groups |

## Shuffled RNA and antibody rows

1. **Prepare the data.** Round ten times log1p RNA counts per 10,000 UMI. Center log1p antibody-derived tag counts within each cell across 29 antibodies. Standardize each protein against a separate reference library and multiply by ten.
2. **Build the input.** Give four RNA rows numbered 1–4 and the corresponding eight-protein profiles in shuffled order A–D. Keep RNA library sizes. Supply no worked pairs.
3. **Request a prediction.** Return one permutation of A–D per quartet. Position i identifies the antibody profile for RNA row i.
4. **Score the output.** Use shared cell barcodes as the key. Average the fraction of correct matches over 24 quartets. A random permutation has expected accuracy of 25%.

## Try the English example

Send [prompt.txt](prompt.txt). Keep the response and evaluation files separate. Run `python scripts/pack_input.py t25` from the repository root to package the input.

**2,458 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

**Query table excerpt** · The full table is in the prompt.

| row | UMI | CD3D | CD3E | CD3G | CD4 | CD8A |
|---|---|---|---|---|---|---|
| 1 | 4976 | 27 | 11 | 20 | 0 | 0 |
| 2 | 12268 | 14 | 19 | 12 | 0 | 0 |
| 3 | 4556 | 0 | 0 | 0 | 0 | 0 |
| 4 | 3692 | 0 | 0 | 0 | 0 | 0 |

<details>
<summary>See the model response from the study</summary>

Quartet G01 · `G01,ACDB`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
id,order
G01,ACDB
G02,ACBD
G03,ADCB
G04,ADCB
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Match accuracy ↑ |
|:---|---:|
| Generalist model | 0.7708 |
| Ridge matching | 0.7708 |

A supervised ridge model matched 74 of the 96 cells correctly.

Every RNA row has exactly one partner among four candidates. Equal numbers of correct matches can arise from different assignments.

Run `llm2bio verify t25` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[MaxFuse](https://doi.org/10.1038/s41587-023-01935-0) · Literature reference

MaxFuse uses neighborhood information to match cells across modalities. This task restricts the search to four candidates and guarantees a unique partner for each RNA row.

[Score evidence](../../../src/llm2bio/data/evidence/t25-paired.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=27)
