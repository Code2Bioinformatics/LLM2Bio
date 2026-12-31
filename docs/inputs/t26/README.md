# T26 · RNA from open chromatin

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t26) · [Data source](https://www.10xgenomics.com/datasets/pbmc-from-a-healthy-donor-no-cell-sorting-3-k-1-standard-2-0-0) · [Attribution](../../../SOURCES.md)

**Can chromatin accessibility reveal which groups of nuclei have higher RNA expression?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Table | 16 groups of 12 nuclei | 10x Multiome, 128 groups |

## Promoter and flank accessibility

1. **Prepare the data.** Group nuclei by accessibility. Sum peak cuts across the transcription start interval and 2 kb on either side, then separately over the remaining flanks out to 25 kb. Divide by the total group cut count and multiply by 100,000.
2. **Build the input.** Show normalized promoter and flank values for 16 loci, plus total cut depth per group. The first table covers eight targets and the second covers eight contextual loci. Keep RNA hidden.
3. **Request a prediction.** Score relative RNA from 0 to 100 for each target across groups within this page. Allow ties.
4. **Score the output.** Compute Spearman correlation with measured group RNA separately for each page and gene. Average the 64 correlations covering 128 groups.

## Try the English example

Send [prompt.txt](prompt.txt). Keep the response and evaluation files separate. Run `python scripts/pack_input.py t26` from the repository root to package the input.

**2,542 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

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
<summary>See the model response from the study</summary>

Group A01-01 · eight RNA scores · `A01-01,1,1,0,0,1,0,86,97`

The response comes from the research session. We [adapted the instructions](../) for the English example.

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

## Full evaluation

| Method | Mean Spearman ρ ↑ |
|:---|---:|
| Generalist model | 0.5935 |
| Normalized ridge | 0.5453 |

Ridge regression predicted RNA from normalized chromatin accessibility features.

Each RNA score ranks one group of 12 nuclei relative to the other groups on its page. The score cannot establish accuracy for individual nuclei.

Run `llm2bio verify t26` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[MultiVI](https://doi.org/10.1038/s41592-023-01909-9) · Literature reference

MultiVI imputes missing RNA from accessibility in individual cells. Here the model sees 16 loci summarized for groups of 12 nuclei.

[Score evidence](../../../src/llm2bio/data/evidence/t26-paired.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=28)
