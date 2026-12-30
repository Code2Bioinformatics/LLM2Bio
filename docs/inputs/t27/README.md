# T27 · Blood cell responses

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t27) · [Data source](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE96583) · [Attribution](../../../SOURCES.md)

**How do expression changes differ between two blood cell types?**

Kang, 640 values · Table · 20 missing values

## Anonymous expression differences

1. **Prepare the data.** Pool measured counts by donor, population and condition. Take log1p counts per 10,000 UMI. Compute the mean control and mean within-donor difference across four reference donors.
2. **Build the input.** Give the held-out baseline and four pairs of reference values on each anonymous row. Include the average of the four differences. Withhold the target difference.
3. **Request a prediction.** Estimate the signed difference between the second condition and control in the same expression units, one value per row.
4. **Score the output.** Compare with separately measured samples from the same donor and population. Compute RMSE across 640 held-out values.

## Try the example

Send [prompt.txt](prompt.txt). Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **1,326 text tokens** using `o200k_base`. The archived text for this example contains 1,660. Both counts exclude images and chat formatting.

**Query table excerpt** · The full table is in the prompt.

| case | target | row | X | B_C |
|---|---|---|---|---|
| B01 | CD4 T cells | R01 | 0.145 | 0.159 |
| B01 | CD4 T cells | R02 | 0.899 | 0.441 |
| B01 | CD4 T cells | R03 | 1.175 | 1.031 |
| B01 | CD4 T cells | R04 | 0.051 | 0.100 |
| B01 | CD4 T cells | R05 | 0.547 | 0.707 |
| B01 | CD4 T cells | R06 | 0.348 | 0.746 |

<details>
<summary>Reveal the recorded model response</summary>

Case B01 · first four differences · `[-0.041,-0.097,-0.254,0.037]`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
{"case":"B01","delta":[-0.041,-0.097,-0.254,0.037,0.069,-0.009,-0.068,-0.196,0.007,-0.033,-0.060,0.015,0.041,-0.017,-0.004,0.041,-0.017,-0.133,-0.146,-0.089]}
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| RMSE ↓ | Value |
|:---|---:|
| Generalist model | 0.13365651 |
| Gene-wise ridge | 0.16957659 |

Fits each feature using only the displayed reference data.

The test concerns missing entries in this table. A same-type reference from other donors achieved lower error.

The register contains one eligible design for this endpoint.

Run `llm2bio verify t27 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[scGen](https://doi.org/10.1038/s41592-019-0494-8) · Not run, adaptation needed

scGen models single-cell profiles. T27 estimates differences between two measured aggregates for each donor and cell population.

[Score evidence](../../../src/llm2bio/data/evidence/handbook-t27.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=29)
