# T26 · RNA from open chromatin

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t26) · [Data source](https://www.10xgenomics.com/datasets/pbmc-from-a-healthy-donor-no-cell-sorting-3-k-1-standard-2-0-0) · [Attribution](../../../SOURCES.md)

**Can chromatin accessibility predict the relative abundance of RNA?**

10x Multiome, 128 groups · Table · 16 groups of 12 nuclei

## Promoter and flank accessibility

1. **Prepare the data.** Group nuclei by accessibility. Sum peak cuts around the transcription start interval within 2 kb and the remaining flanks out to 25 kb. Divide by group depth and multiply by 100,000.
2. **Build the input.** Provide normalized promoter/flank pairs and total cut depth for 16 loci. The first table contains eight targets and the second gives eight contextual loci. Keep RNA hidden.
3. **Request a prediction.** Score relative RNA from 0 to 100 for each target across groups within this page. Allow ties.
4. **Score the output.** Compute Spearman correlation with measured group RNA separately for each page and gene. Average the 64 correlations covering 128 groups.

## Try the example

Send [prompt.txt](prompt.txt). Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **2,542 text tokens** using `o200k_base`. The archived text for this example contains 3,025. Both counts exclude images and chat formatting.

**Query table excerpt** · The full table is in the prompt.

| id | D | CD3D | IL7R | CD79A |
|---|---|---|---|---|
| A01-01 | 180749 | 0.00/8.30 | 0.00/0.00 | 1.11/12.72 |
| A01-02 | 163420 | 9.79/9.79 | 6.73/8.57 | 3.67/21.42 |
| A01-03 | 149094 | 1.34/12.74 | 9.39/6.71 | 8.72/26.83 |
| A01-04 | 77331 | 0.00/5.17 | 0.00/0.00 | 0.00/29.74 |
| A01-05 | 152146 | 7.23/9.86 | 3.94/7.23 | 3.94/21.69 |
| A01-06 | 113434 | 0.00/5.29 | 1.76/0.00 | 0.00/10.58 |

<details>
<summary>Reveal the recorded model response</summary>

Group A01-01 · eight RNA scores · `A01-01,1,1,0,0,1,0,86,97`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
id,CD3D,IL7R,CD79A,MS4A1,NKG7,GNLY,LST1,LYZ
A01-01,1,1,0,0,1,0,86,97
A01-02,97,94,0,0,14,0,1,2
A01-03,89,91,0,0,21,3,1,2
A01-04,1,1,0,0,2,0,78,93
A01-05,92,78,0,0,6,0,1,2
A01-06,1,3,9,7,1,0,82,75
A01-07,83,89,0,0,16,0,1,2
A01-08,1,2,0,0,2,0,93,89
A01-09,90,82,0,0,5,0,1,2
A01-10,70,11,0,0,99,98,2,2
A01-11,2,1,0,0,5,0,90,62
A01-12,42,49,98,98,68,70,7,6
A01-13,1,2,0,0,3,0,96,91
A01-14,88,96,0,0,10,1,1,2
A01-15,81,73,0,0,38,15,1,2
A01-16,86,80,0,0,9,0,1,2
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Mean Spearman ρ ↑ | Value |
|:---|---:|
| Generalist model | 0.59353537 |
| Normalized ridge | 0.54526177 |

Supervised ridge regression on normalized inputs.

The measurements represent groups of nuclei. Each score is relative to the other groups on that page.

Selected retrospectively from 2 eligible conditions for this endpoint.

Run `llm2bio verify t26 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[MultiVI](https://doi.org/10.1038/s41592-023-01909-9) · Not run, adaptation needed

MultiVI imputes missing RNA from accessibility at cell level. The reader saw 16 loci summarized for groups of 12 nuclei.

[Score evidence](../../../src/llm2bio/data/evidence/handbook-t26.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=28)
