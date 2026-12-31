# T09 · Clone fate bias

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t09) · [Data source](https://pmc.ncbi.nlm.nih.gov/articles/PMC7608074/) · [Attribution](../../../SOURCES.md)

**How well do early RNA profiles predict the monocyte fraction among a clone’s later monocytes and neutrophils?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Table | 21 clone profiles | LARRY, 96 clones |

## Early clone expression and detection

1. **Prepare the data.** For each clone, average log1p expression over all its undifferentiated day-2 members. Compute nonzero rates for seven monocyte and seven neutrophil markers separately.
2. **Build the input.** One row contains 14 named expression means, two detection percentages and the number of early cells. Later lineage counts are hidden.
3. **Request a prediction.** Estimate the later proportion of monocytes among monocytes and neutrophils as an integer percentage. Ties are allowed.
4. **Score the output.** Use lineage barcodes to pool monocytes and neutrophils on days 4 and 6. Compute Spearman’s ρ between estimated and measured monocyte fractions for the 96 evaluation clones.

## Try the English example

Send [prompt.txt](prompt.txt). Keep the response and evaluation files separate. Run `python scripts/pack_input.py t09` from the repository root to package the input.

**1,196 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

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
<summary>See the model response from the study</summary>

Second row · monocyte percentage · `62`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
{"01":[79,62,50,30,50,43,44,19,4,41,35,8,7,71,21,12,33,42,97,50,68]}
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Spearman rho ↑ |
|:---|---:|
| Generalist model | 0.4442 |
| Ridge score | 0.4007 |

Ridge regression used one early cell per clone and was fitted on 203 other eligible clones.

The pages mix evaluation clones with other clones. The outcome describes sampled relatives from two lineages. The fate of any individual early cell remains unknown.

Run `llm2bio verify t09` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[CoSpar](https://doi.org/10.1038/s41587-022-01209-1) · Literature reference

CoSpar learns transitions with lineage information. The generalist model saw averages over all available early members of each clone, with later lineage counts hidden.

[Score evidence](../../../src/llm2bio/data/evidence/t09-model.json) · [Control evidence](../../../src/llm2bio/data/evidence/t09.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=11)
