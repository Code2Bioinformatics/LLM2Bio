# T24 · Surface proteins from RNA

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t24) · [Data source](https://www.10xgenomics.com/datasets/5-k-peripheral-blood-mononuclear-cells-pbm-cs-from-a-healthy-donor-with-cell-surface-proteins-next-gem-3-1-standard-3-1-0) · [Attribution](../../../SOURCES.md)

**How well do RNA profiles predict eight surface protein signals?**

10x PBMCs, 96 cells · Image + table · 24 query cells and eight anchors

## RNA heatmaps and paired distributions

1. **Prepare the data.** Multiply log1p RNA counts per 10,000 UMI by ten and round. Center log1p ADT within each cell across 29 antibodies, standardize by reference protein and multiply by ten.
2. **Build the input.** Align 36 RNA features in the queries and eight reference averages. Add exact tables and paired RNA–protein distributions from 4,158 cells in the v3 library. Hide query proteins.
3. **Request a prediction.** Estimate eight signed antibody values per Next GEM cell, from CD3 through CD56. A value of ten is one reference SD above the mean.
4. **Score the output.** Across the 96 cells, rank predictions and measured ADTs separately for each protein. Average the eight Spearman correlations.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **3,437 text tokens** using `o200k_base`. The archived text for this example contains 3,412. Both counts exclude images and chat formatting.

[![Queries and anchors](01.png)](01.png)

*Preview of 01.png · Queries and anchors*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Queries and anchors | 2034 × 1510 |
| [02.png](02.png) | Paired reference | 1860 × 1718 |

<details>
<summary>Reveal the recorded model response</summary>

Cell R085 · eight protein scores · `R085,12,8.5,-3,-7,-3,-4,-3,-3`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
id,CD3,CD4,CD8a,CD14,CD16,CD19,CD20,CD56
R085,12,8.5,-3,-7,-3,-4,-3,-3
R067,10,10,-3,-7,-3,-4,-2,-3
R003,11,10.5,-3.5,-7.5,-3.5,-4,-3,-3.5
R062,-10,2,-2,5,-2,-1,-2,-2
R025,10,11,-3,-7,-3,-4,-2,-3
R079,-3,-14,3,-6,29,-2,-2,25
R061,-9,-1,-2,14,-3,-1,-3,-2
R035,11.5,9,-1,-7,-3,-4,-3,-3
R012,8,-13,31,-6,-2,-2,-1,-3
R068,-9,0,-2,6,-1,-1,-2,-2
R011,10,9,-3,-7,-3,-4,-3,-3
R060,9.5,10,-3,-7,-3,-4,-3,-3
R074,-9,-1,-2,13.5,-3,-1,-3,-2
R014,-10,1,-2.5,14,-4,-2,-3,-2.5
R008,8.5,9.5,-3,-7,-3,-4,-3,-3
R078,-4,-14,4,-6,30,-2,-2,27
R028,11,7,-1,-7,-3,-4,-2,-3
R069,10,9.5,-3.5,-7.5,-3.5,-4,-3,-3.5
R027,9.5,8,-2,-7,-3,-4,-3,-3
R055,-9.5,0.5,-2,15,-3,-1,-3,-2
R087,10.5,10.5,-3,-7,-3,-4,-3,-3
R089,-9,-1.5,-2,14,-3.5,-1,-3,-2
R082,9,7,-2,-7,-3,-4,-3,-3
R058,-9,-14,-2,-7,-3,32,34,-2
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Mean Spearman ρ ↑ | Value |
|:---|---:|
| Generalist model | 0.52527739 |
| Prototype match | 0.51051200 |

Matches each profile to a labeled RNA prototype.

The selected grouping used four pages of 24. Performance depends on grouping and on the extra paired reference cells.

Selected retrospectively from 11 eligible conditions for this endpoint.

Run `llm2bio verify t24 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[cTP-net](https://doi.org/10.1038/s41467-020-14391-0) · Not run, adaptation needed

cTP-net learns from paired single cells. The selected display includes development summaries and RNA–ADT density plots from 4,158 cells. It uses four pages of 24 test cells.

[Score evidence](../../../src/llm2bio/data/evidence/selected-t24.json) · [Control evidence](../../../src/llm2bio/data/evidence/handbook-t24.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=26)
