# T37 · Fluorescence forecasting

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t37) · [Data source](https://doi.org/10.5281/zenodo.8143826) · [Attribution](../../../SOURCES.md)

**Can four hourly measurements predict two fluorescence signals in the same cell one and two hours later?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Table | Eight cells and four worked examples | MCF7, 32 complete tracks in recording 233 |

## Two-reporter time series

1. **Prepare the data.** Use the last four hourly observations of nuclear Cdt1 and Geminin in each cell. Keep a fixed 0–10,000 scale without per-cell rescaling. Select tracks with complete measurements through both forecast horizons.
2. **Build the input.** Show four complete examples from recording 230. For each query in recording 233, give the two readings at −180, −120, −60 and 0 minutes. Withhold the readings at both future times.
3. **Request a prediction.** Forecast the two levels at +60 and +120 minutes, in A60, B60, A120, B120 order. Keep predictions within the measurement range.
4. **Score the output.** Compare with the two later observations of the same cell. Average absolute error across all four values for each of the 32 complete tracks in recording 233.

## Try the English example

Send [prompt.txt](prompt.txt). Keep the response and evaluation files separate. Run `python scripts/pack_input.py t37` from the repository root to package the input.

**898 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

**Query table excerpt** · The full table is in the prompt.

| ID | −180 | −120 | −60 | 0 |
|---|---|---|---|---|
| Q1 | 24.72, 18.12 | 33.84, 35.83 | 54.41, 797.81 | 75.36, 81.17 |
| Q2 | 9685.73, 1094.15 | 9871.29, 1350.32 | 9497.57, 1351.23 | 9819.88, 1532.96 |
| Q3 | 31.24, 0.73 | 39.47, 0.17 | 62.96, 0.67 | 85.80, 1.40 |
| Q4 | 0.00, 0.10 | 0.09, 0.28 | 0.00, 0.00 | 0.00, 0.26 |
| Q5 | 2244.35, 19.48 | 2359.85, 16.28 | 2264.71, 16.31 | 2387.23, 17.11 |

<details>
<summary>See the model response from the study</summary>

Cell Q1 · four future levels · `Q1,99,65,128,75`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
id,A60,B60,A120,B120
Q1,99,65,128,75
Q2,9790,1680,9690,1840
Q3,116,1.1,151,1.4
Q4,0,0.15,0,0.15
Q5,2420,17,2460,18
Q6,0,2200,0,2710
Q7,0,5950,0,5900
Q8,1020,34,1335,41
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Scaled MAE ↓ |
|:---|---:|
| Generalist model | 94.7917 |
| Linear trend | 101.7356 |

For each reporter, the control fitted a line to the four observed values and extrapolated to both forecast times.

The main score requires complete tracks. When eligibility depended only on past observations, mean absolute errors for the model and linear trend were 173.7877 and 144.7176 in recording 233, and 38.7751 and 52.4470 in recording 223.

Run `llm2bio verify t37` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[Damped Holt](https://doi.org/10.1287/mnsc.31.10.1237) · Local forecasting fit

The paired control extrapolates a linear trend. A separate damped Holt forecast with settings fixed on development histories had a mean absolute error of 104.9872 on these 32 tracks.

[Score evidence](../../../src/llm2bio/data/evidence/t37-model.json) · [Reference data](https://doi.org/10.5281/zenodo.8143826) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=39)
