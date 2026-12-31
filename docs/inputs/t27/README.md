# T27 · Blood cell responses

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t27) · [Data source](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE96583) · [Attribution](../../../SOURCES.md)

**Can a generalist model recover missing expression differences between two conditions for the same donor and blood cell population?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Table | 20 missing values | Kang, 640 values |

## Anonymous expression differences

1. **Prepare the data.** Pool counts by donor, cell population and condition. Take log1p counts per 10,000 UMI. For each of four reference populations, average the control levels and within-donor differences over four other donors.
2. **Build the input.** For each anonymous feature, show the query baseline, the mean control and mean change for each reference population, and the average of those four changes. Hide the query change.
3. **Request a prediction.** Estimate the signed difference between the second condition and control in the same expression units, one value per row.
4. **Score the output.** Compare predictions with the measured differences for each donor and population. Compute root mean squared error across 640 hidden values.

## Try the English example

Send [prompt.txt](prompt.txt). Keep the response and evaluation files separate. Run `python scripts/pack_input.py t27` from the repository root to package the input.

**1,326 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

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
<summary>See the model response from the study</summary>

Case B01 · first four differences · `[-0.041,-0.097,-0.254,0.037]`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
{"case":"B01","delta":[-0.041,-0.097,-0.254,0.037,0.069,-0.009,-0.068,-0.196,0.007,-0.033,-0.060,0.015,0.041,-0.017,-0.004,0.041,-0.017,-0.133,-0.146,-0.089]}
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | RMSE ↓ |
|:---|---:|
| Generalist model | 0.1337 |
| Gene-wise ridge | 0.1696 |

Ridge regression fitted a separate model for each feature using the displayed reference data.

This is completion of a table of measured responses. An additional comparison using the same cell type from other donors achieved lower error.

Run `llm2bio verify t27` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[scGen](https://doi.org/10.1038/s41592-019-0494-8) · Literature reference

scGen models single-cell profiles. The target here is a difference between two measured aggregates from the same donor and cell population.

[Score evidence](../../../src/llm2bio/data/evidence/t27-paired.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=29)
