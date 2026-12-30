# T09 · Clone fate bias

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t09) · [Data source](https://pmc.ncbi.nlm.nih.gov/articles/PMC7608074/) · [Attribution](../../../SOURCES.md)

**What fraction of a clone’s later monocytes and neutrophils will be monocytes?**

LARRY, 96 clones · Table · 21 clone profiles

## Early clone expression and detection

1. **Prepare the data.** For each clone, average log1p expression over all its undifferentiated day-2 members. Compute nonzero rates for seven monocyte and seven neutrophil markers separately.
2. **Build the input.** One row contains 14 named expression means, two detection percentages and the number of early cells. Later lineage counts are hidden.
3. **Request a prediction.** Estimate the later proportion of monocytes among monocytes and neutrophils as an integer percentage. Ties are allowed.
4. **Score the output.** Use lineage barcodes to pool the two lineages on days 4 and 6. Compute Spearman correlation for 96 new clones from the mixed pages.

## Try the example

Send [prompt.txt](prompt.txt). Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **1,196 text tokens** using `o200k_base`. The archived text for this example contains 1,211. Both counts exclude images and chat formatting.

This page was read alongside other pages in the original experiment. The example contains one page and its corresponding answer.

**Query table excerpt** · The full table is in the prompt.

| id | Csf1r | Irf8 | Klf4 | Ly86 | Fcgr1 | Ctss |
|---|---|---|---|---|---|---|
| 1 | 0 | 0.458 | 0 | 0 | 0 | 0 |
| 2 | 0.168 | 0.168 | 0 | 0 | 0 | 0.084 |
| 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| 6 | 0 | 0 | 0 | 0 | 0 | 0 |

<details>
<summary>Reveal the recorded model response</summary>

Second row · monocyte percentage · `62`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
{"01":[79,62,50,30,50,43,44,19,4,41,35,8,7,71,21,12,33,42,97,50,68]}
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Spearman rho ↑ | Value |
|:---|---:|
| Generalist model | 0.44422916 |
| Ridge score | 0.40067976 |

The fit used 203 other eligible clones.

The pages interleave previously sampled and new clones. The outcome describes relatives in two lineages, without tracking one cell through time.

Selected retrospectively from 2 eligible conditions for this endpoint.

Run `llm2bio verify t09 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[CoSpar](https://doi.org/10.1038/s41587-022-01209-1) · Not run, adaptation needed

The selected reader saw all available early members of each clone. CoSpar learns transitions with lineage information. Later observations of a test clone would reveal its outcome.

[Score evidence](../../../src/llm2bio/data/evidence/selected-t09.json) · [Control evidence](../../../src/llm2bio/data/evidence/t09.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=11)
