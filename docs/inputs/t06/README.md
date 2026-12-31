# T06 · Cell-type annotation

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t06) · [Data source](https://pubmed.ncbi.nlm.nih.gov/27667665/) · [Attribution](../../../SOURCES.md)

**Can a generalist model identify islet cell types from 32 RNA markers when the four major hormone genes are hidden?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Table | 24 islet cells | Xin islets, 96 cells |

## Ungrouped marker table

1. **Prepare the data.** Compute gene-wise z-scores of log1p RPKM across 1,600 unlabeled cells. Clip to ±3 and round to two decimals. Mask GCG, INS, PPY, SST and their aliases.
2. **Build the input.** Show one cell per row and 32 named marker genes in shuffled columns. Supply four possible cell types without specifying class frequencies.
3. **Request a prediction.** Return one of alpha, beta, delta or PP for each cell in the original row order.
4. **Score the output.** Compare with the published expression-based annotation. Average the four class F1 scores over 96 cells.

## Try the English example

Send [prompt.txt](prompt.txt). Keep the response and evaluation files separate. Run `python scripts/pack_input.py t06` from the repository root to package the input.

**3,856 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

**Query table excerpt** · The full table is in the prompt.

| row | SEC11C | FAP | GC | IRX2 | ETV1 | ABCC9 |
|---|---|---|---|---|---|---|
| 01 | 1.21 | -1.11 | 1.44 | -0.92 | 1.22 | -0.33 |
| 02 | -0.14 | -0.90 | -1.28 | -0.92 | 1.11 | -0.07 |
| 03 | -0.35 | -1.11 | 1.06 | -0.92 | 1.96 | 1.03 |
| 04 | 0.98 | 1.37 | 0.82 | 1.66 | 0.75 | -0.72 |
| 05 | 0.57 | -1.11 | 1.19 | 1.88 | 0.34 | 0.44 |
| 06 | 1.73 | -1.11 | -1.19 | -0.92 | 1.32 | -0.67 |

<details>
<summary>See the model response from the study</summary>

First four rows · `["PP","beta","PP","alpha"]`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
["PP","beta","PP","alpha","PP","delta","delta","delta","alpha","beta","delta","delta","beta","PP","PP","alpha","PP","delta","alpha","alpha","delta","beta","PP","PP"]
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Macro F1 ↑ |
|:---|---:|
| Generalist model | 0.9896 |
| Nearest centroid | 0.9896 |

The nearest-centroid classifier used labeled cells from the other donors to estimate a mean profile for each type.

The model and the classifier misclassified the same cell. The published cell types were themselves assigned from gene expression.

Run `llm2bio verify t06` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[SingleR](https://doi.org/10.1038/s41590-018-0276-y) · Literature reference

SingleR annotates cells from reference transcriptomes. Published tests used different references and feature panels.

[Score evidence](../../../src/llm2bio/data/evidence/t06.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=8)
