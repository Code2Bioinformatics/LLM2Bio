# T21 · Expression super-resolution

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t21) · [Data source](https://doi.org/10.1038/s41592-018-0175-z) · [Attribution](../../../SOURCES.md)

**Given the total count for each target gene, how should a generalist model divide it among four cells?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image + table | 31 bins with four cells each | osmFISH, 217 bins |

## Guide maps, reference counts and bin totals

1. **Prepare the data.** Deduplicate positions and select 40 µm squares with four cells. Keep cell coordinates, areas and 29 guide counts. Pool Gad2, Aldoc, Plp1 and Tbr1 within each square, hiding the individual counts.
2. **Build the input.** Combine a section overview and local maps of eight guide genes with exact counts for 29 guides. Include target summaries from 302 spatially separated reference cells and the four target totals for each bin.
3. **Request a prediction.** Write one group of four nonnegative cell weights per gene in A–D order. Use at least one positive weight for a positive total and four zeros for a zero total.
4. **Score the output.** Rescale weights to the measured totals in 217 bins. For each gene, divide the sum of squared errors by the error from splitting each total equally and subtract the ratio from one. Average the four reductions.

## Try the English example

Send [prompt.txt](prompt.txt) and the numbered images in file order. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t21` from the repository root to package the input.

**15,886 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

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
| [06.png](06.png) | Reference counts | 1690 × 1140 |

<details>
<summary>See the model response from the study</summary>

Bin 01 · Gad2 weights A–D · `4 6 8 5`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
01 4 6 8 5 | 2 6 10 3 | 2 4 2 3 | 14 6 26 18
02 14 6 32 8 | 4 5 7 3 | 2 8 8 4 | 7 5 7 4
03 2 8 4 5 | 3 7 5 6 | 0 0 0 0 | 3 7 5 6
04 2 2 1 3 | 2 5 2 14 | 1 4 1 3 | 3 14 3 18
05 6 5 10 0.6 | 3 4 5 0.3 | 2 9 1.4 0.6 | 12 7 48 1
06 7 3 4 1 | 12 10 7 55 | 5 4 2 1 | 11 5 8 3
07 3 4 1.6 0.4 | 5 4 0.7 0.3 | 4 5 0.7 0.3 | 7 8 1.4 0.6
08 8 4 4 4 | 9 4 4 4 | 0 0 0 0 | 31 12 14 15
09 4 2 6 3 | 5 5 12 7 | 2 1 3 4 | 7 3 10 4
10 4 7 5 3 | 9 5 3 4 | 20 31 37 28 | 9 9 9 8
11 4 0.8 1.2 2 | 4 0.6 0.9 1.5 | 0 0 0 0 | 5 1 1 2
12 3 10 53 7 | 6 18 27 16 | 1 3 4 5 | 7 24 11 28
13 4 2 1.5 1.5 | 7 5 4 2 | 6 2 2 1 | 15 19 15 4
14 7 2 2 3 | 8 4 4 9 | 4 3 27 2 | 30 16 5 9
15 9 9 9 8 | 14 19 13 8 | 0 0 0 0 | 25 26 28 19
16 2 0.6 0.4 3 | 12 3 2 8 | 4 1 1 3 | 6 2 1 7
17 4 4 2 3 | 13 17 6 17 | 3 3 2 2 | 22 15 12 26
18 6 7 16 13 | 15 2 4 22 | 1 12 25 3 | 4 3 6 7
19 7 4 6 5 | 10 11 13 8 | 2 1.5 2 3 | 19 17 23 13
20 2 2 2 3 | 2 2 3 2 | 33 5 22 39 | 9 6 8 7
21 1 3 2 5 | 5 14 13 27 | 1 2 1 3 | 13 44 31 35
22 2 8 7 7 | 1 3 2 2 | 7 17 16 20 | 2 7 6 5
23 1 1 3 3 | 3 19 8 10 | 1 2 3 4 | 8 9 24 32
24 10 12 11 17 | 5 6 6 5 | 3 3 2 2 | 49 23 49 41
25 2 2 0.6 2.4 | 2 4 1 2 | 3 2 2 1 | 21 20 6 11
26 41 176 36 20 | 2 4 2 1 | 2 7 3 2 | 7 21 9 4
27 72 6 23 10 | 10 2 6 4 | 2 17 4 14 | 10 3 3 3
28 7 10 111 7 | 7 9 20 8 | 3 3 3 6 | 46 51 9 37
29 6 5 3 2 | 3 4 3 1 | 2 1.5 1 0.5 | 4 7 5 2
30 4 83 2 9 | 7 89 8 35 | 1 3 1 3 | 4 7 4 16
31 4 6 9 13 | 2 2 3 3 | 4 7 13 20 | 4 6 10 15
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | SSE reduction ↑ |
|:---|---:|
| Generalist model | 0.5760 |
| Blocked ridge | 0.5436 |

Ridge regression used cell area and eight guide genes, holding out one spatial band at a time. Its predictions were rescaled to the measured totals.

Cell positions and bin totals are known. The model also sees summaries from 302 cells in the same section. This task tests allocation under those constraints.

Run `llm2bio verify t21` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[Thor](https://doi.org/10.1038/s41467-025-62593-1) · Literature reference

Thor uses spot RNA and histology. This task supplies known cell locations, 29 guide genes, target totals and summaries from 302 reference cells in the same section.

[Score evidence](../../../src/llm2bio/data/evidence/t21-model.json) · [Control evidence](../../../src/llm2bio/data/evidence/t21.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=23)
