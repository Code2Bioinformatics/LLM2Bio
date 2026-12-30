# T37 · Fluorescence forecasting

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t37) · [Data source](https://doi.org/10.5281/zenodo.8143826) · [Attribution](../../../SOURCES.md)

**What will two fluorescence reporters read one and two hours later?**

MCF7, 32 complete tracks in recording 233 · Table · Eight cells and four worked examples

## Two-reporter time series

1. **Prepare the data.** Use the last four hourly observations of nuclear Cdt1 and Geminin in each cell. Keep a fixed 0–10,000 scale without per-cell rescaling. Select tracks with complete measurements through both forecast horizons.
2. **Build the input.** Show four complete examples from a different experiment. For each query, give the two readings at −180, −120, −60 and 0 minutes. Withhold both future observations.
3. **Request a prediction.** Forecast the two levels at +60 and +120 minutes, in A60, B60, A120, B120 order. Keep predictions within the measurement range.
4. **Score the output.** Compare with the two later observations of the same cell. Average absolute error across all four values for each of the 32 complete tracks in recording 233.

## Try the example

Send [prompt.txt](prompt.txt). Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **898 text tokens** using `o200k_base`. The archived text for this example contains 898. Both counts exclude images and chat formatting.

**Query table excerpt** · The full table is in the prompt.

| ID | −180 | −120 | −60 | 0 |
|---|---|---|---|---|
| Q1 | 24.72, 18.12 | 33.84, 35.83 | 54.41, 797.81 | 75.36, 81.17 |
| Q2 | 9685.73, 1094.15 | 9871.29, 1350.32 | 9497.57, 1351.23 | 9819.88, 1532.96 |
| Q3 | 31.24, 0.73 | 39.47, 0.17 | 62.96, 0.67 | 85.80, 1.40 |
| Q4 | 0.00, 0.10 | 0.09, 0.28 | 0.00, 0.00 | 0.00, 0.26 |
| Q5 | 2244.35, 19.48 | 2359.85, 16.28 | 2264.71, 16.31 | 2387.23, 17.11 |

<details>
<summary>Reveal the recorded model response</summary>

Cell Q1 · four future levels · `Q1,99,65,128,75`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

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

## Evaluation across the study

| Scaled MAE ↓ | Value |
|:---|---:|
| Generalist model | 94.79167878 |
| Linear trend | 101.73555967 |

The control fitted a separate line to the four observed hours for each channel and extrapolated to both horizons.

Selection requires complete follow-up. When enrollment used only past observations, MAE was 173.7877 versus 144.7176 for a linear trend in recording 233 and 38.7751 versus 52.4470 in recording 223.

The primary cohort has 32 complete tracks from four wells. History-based samples are separate checks.

Run `llm2bio verify t37 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[Damped Holt](https://doi.org/10.1287/mnsc.31.10.1237) · Local forecasting fit

Damped Holt scored 104.9872 on these 32 tracks. Its trend settings were fixed using development histories.

[Score evidence](../../../src/llm2bio/data/evidence/selected-t37.json) · [Reference data](https://doi.org/10.5281/zenodo.8143692) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=39)
