# T22 · Masked gene detection

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t22) · [Data source](https://doi.org/10.1038/s41592-018-0175-z) · [Attribution](../../../SOURCES.md)

**Can a generalist model predict which cells have detectable RNA for four hidden genes without knowing any target totals?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image + table | 31 fields with four cells each | osmFISH, 868 cells |

## Guide maps and reference detection rates

1. **Prepare the data.** Deduplicate osmFISH positions and keep cell areas and counts for 29 guide genes. Hide Gad2, Aldoc, Plp1 and Tbr1 throughout the query fields, including every field total.
2. **Build the input.** Show a section overview and local maps of eight guide genes alongside counts for all 29 guides. Include target detection rates from 302 spatially separated reference cells.
3. **Request a prediction.** Write one group per cell A–D. Within each group, give four independent detection scores from 0 to 100 in gene order. Keep the same scale across fields.
4. **Score the output.** A measured count of at least one molecule is positive. Calculate AUROC across 868 cells per gene and average the four AUROCs.

## Try the English example

Send [prompt.txt](prompt.txt) and the numbered images in file order. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t22` from the repository root to package the input.

**15,188 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

Start with the instructions in prompt.txt. The preview opens on a query sheet. All reference sheets are included.

[![Fields 01–08](02.png)](02.png)

*Preview of 02.png · Fields 01–08*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Section | 1770 × 1270 |
| [02.png](02.png) | Fields 01–08 | 1800 × 1581 |
| [03.png](03.png) | Fields 09–16 | 1800 × 1581 |
| [04.png](04.png) | Fields 17–24 | 1800 × 1581 |
| [05.png](05.png) | Fields 25–31 | 1800 × 1403 |
| [06.png](06.png) | Detection rates | 1690 × 1140 |

<details>
<summary>See the model response from the study</summary>

Field 01 · cell A, four genes · `94 82 40 99`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
01 94 82 40 99 | 98 99 62 97 | 97 98 56 100 | 97 90 55 100
02 99 84 54 97 | 97 90 76 95 | 100 94 78 96 | 99 81 53 94
03 82 62 24 96 | 97 92 61 100 | 92 84 50 99 | 94 86 48 99
04 87 64 28 93 | 95 81 52 100 | 75 54 21 91 | 94 88 47 100
05 93 79 74 99 | 91 80 99 96 | 94 79 78 100 | 35 25 61 46
06 100 95 76 100 | 98 93 62 99 | 98 90 56 100 | 83 99 25 91
07 89 92 49 90 | 97 94 70 97 | 58 47 20 54 | 29 24 14 31
08 98 93 52 100 | 91 80 32 98 | 92 83 36 99 | 89 76 34 99
09 97 84 48 100 | 84 69 31 97 | 98 93 60 100 | 96 87 57 99
10 95 98 99 95 | 99 95 100 98 | 98 92 99 98 | 94 90 99 96
11 93 99 61 94 | 69 64 35 73 | 77 80 36 81 | 87 89 56 91
12 79 69 32 90 | 98 95 73 100 | 100 87 76 94 | 91 84 82 98
13 99 98 86 100 | 99 94 69 100 | 97 90 57 100 | 97 84 42 98
14 99 94 88 100 | 92 75 81 100 | 96 79 100 98 | 96 87 77 99
15 96 100 38 96 | 94 100 31 94 | 93 99 48 95 | 93 98 36 95
16 98 97 83 100 | 87 74 52 97 | 75 59 39 89 | 99 94 84 100
17 99 95 60 100 | 99 98 71 100 | 96 89 50 99 | 97 95 52 100
18 86 100 57 92 | 93 78 97 93 | 99 92 99 98 | 97 100 80 98
19 99 94 68 100 | 97 93 56 100 | 98 92 61 100 | 97 91 73 100
20 96 87 100 97 | 94 88 84 97 | 94 91 96 96 | 96 87 100 97
21 90 75 45 97 | 98 91 69 100 | 94 87 64 99 | 98 97 81 100
22 73 49 95 78 | 90 72 99 91 | 88 71 99 90 | 89 69 100 91
23 81 60 59 96 | 92 97 68 99 | 98 89 79 100 | 99 95 89 100
24 97 88 87 100 | 98 93 85 99 | 97 91 83 100 | 99 94 86 100
25 96 89 64 100 | 94 88 58 99 | 80 59 34 94 | 95 78 39 98
26 99 89 69 97 | 100 97 88 100 | 99 95 75 98 | 96 81 52 93
27 100 93 75 99 | 93 71 100 93 | 98 92 81 96 | 96 90 99 95
28 95 78 74 100 | 98 83 72 100 | 100 95 64 96 | 95 84 80 100
29 99 93 86 99 | 99 96 87 100 | 97 91 80 100 | 93 81 63 98
30 97 88 51 99 | 100 96 58 98 | 86 74 33 97 | 99 96 68 100
31 89 80 90 91 | 93 85 97 94 | 95 91 100 96 | 98 93 100 98
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Macro AUROC ↑ |
|:---|---:|
| Generalist model | 0.8116 |
| Blocked logistic | 0.7686 |

Logistic regression used cell area and eight guide genes, with spatial blocks held out for evaluation.

Nondetection can reflect assay sensitivity. All query and reference cells come from one section. No target totals are available for the query fields.

Run `llm2bio verify t22` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[scProjection](https://doi.org/10.1038/s41467-023-40744-6) · Literature reference

scProjection masks one of 33 osmFISH genes using a separate atlas. Here four genes are hidden together, with 29 guide genes and 302 reference cells from the same section.

[Score evidence](../../../src/llm2bio/data/evidence/t22-model.json) · [Control evidence](../../../src/llm2bio/data/evidence/t22.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=24)
