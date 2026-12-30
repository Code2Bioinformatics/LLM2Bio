# T06 · Cell-type annotation

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t06) · [Data source](https://pubmed.ncbi.nlm.nih.gov/27667665/) · [Attribution](../../../SOURCES.md)

**Which of four endocrine cell types does each RNA profile represent?**

Xin islets, 96 cells · Table · 24 islet cells

## Ungrouped marker table

1. **Prepare the data.** Compute gene-wise z-scores of log1p RPKM across 1,600 unlabeled cells. Clip to ±3 and round to two decimals. Mask GCG, INS, PPY, SST and their aliases.
2. **Build the input.** Show 32 named marker columns in shuffled order. Each row represents one cell. The reader receives four class names and no class quotas.
3. **Request a prediction.** Return one of alpha, beta, delta or PP for each cell in the original row order.
4. **Score the output.** Compare with the published expression-based annotation. Average the four class F1 scores over 96 cells.

## Try the example

Send [prompt.txt](prompt.txt). Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **3,856 text tokens** using `o200k_base`. The archived text for this example contains 3,860. Both counts exclude images and chat formatting.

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
<summary>Reveal the recorded model response</summary>

First four rows · `["PP","beta","PP","alpha"]`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
["PP","beta","PP","alpha","PP","delta","delta","delta","alpha","beta","delta","delta","beta","PP","PP","alpha","PP","delta","alpha","alpha","delta","beta","PP","PP"]
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Macro F1 ↑ | Value |
|:---|---:|
| Generalist model | 0.98957881 |
| Nearest centroid | 0.98957881 |

Centroids used labels from the other donors.

Both methods made the same single error. The reference labels themselves were based on expression.

The register contains one eligible design for this endpoint.

Run `llm2bio verify t06 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[SingleR](https://doi.org/10.1038/s41590-018-0276-y) · Not run, adaptation needed

SingleR annotates cells from reference transcriptomes. Published tests used different references and feature panels.

[Score evidence](../../../src/llm2bio/data/evidence/t06.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=8)
