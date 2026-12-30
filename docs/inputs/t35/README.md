# T35 · Double-positive sort events

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t35) · [Data source](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE135382) · [Attribution](../../../SOURCES.md)

**Which measured events came from the double-positive sorting gate?**

PIC-seq, 48 events in replicate 4 · Table · 12 sorting events

## Depth-matched marker counts

1. **Prepare the data.** Subsample the recorded PIC-seq profiles to 700 counts per event. Retain six T-cell markers and six antigen presentation or myeloid markers. Prepare means from the labeled events in replicate 1.
2. **Build the input.** Put means for the three sorting gates above a table of anonymous events. Use the same 12 columns, including zeros. Hide gate labels for the query rows.
3. **Request a prediction.** Estimate the chance of the TCRb+ CD11c+ double-positive gate for each event as an integer from 0 to 100.
4. **Score the output.** Use the recorded gate as the binary label. Calculate AUROC across 48 events in replicate 4. The same format scored 0.8837 on replicate 2.

## Try the example

Send [prompt.txt](prompt.txt). Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **796 text tokens** using `o200k_base`. The archived text for this example contains 796. Both counts exclude images and chat formatting.

**Query table excerpt** · The full table is in the prompt.

| id | Trac | Trbc1 | Trbc2 | Cd3d | Cd3e | Lck |
|---|---|---|---|---|---|---|
| Q01 | 0 | 0 | 1 | 0 | 0 | 0 |
| Q02 | 0 | 0 | 2 | 0 | 0 | 0 |
| Q03 | 2 | 0 | 3 | 2 | 0 | 0 |
| Q04 | 0 | 0 | 0 | 0 | 0 | 0 |
| Q05 | 0 | 0 | 0 | 0 | 0 | 0 |
| Q06 | 0 | 1 | 2 | 0 | 0 | 1 |

<details>
<summary>Reveal the recorded model response</summary>

Event Q01 · probability in percent · `Q01,36`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
id,p_double
Q01,36
Q02,22
Q03,2
Q04,39
Q05,48
Q06,5
Q07,23
Q08,74
Q09,35
Q10,91
Q11,9
Q12,49
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| AUROC ↑ | Value |
|:---|---:|
| Generalist model | 0.89322917 |
| Scrublet | 0.79340278 |

Scrublet 0.2.3 used 1,433 unlabeled eligible wells. Readers saw labeled gate means from replicate 1.

The reference is the sorting gate. A positive call cannot establish physical contact or signaling.

Replicate 4 is the primary study. Replicate 2 is a separate check using the same marker table.

Run `llm2bio verify t35 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[Scrublet](https://doi.org/10.1016/j.cels.2018.11.005) · Local package run

Scrublet estimates technical doublets. The measured outcome here is a double-positive sort gate.

[Score evidence](../../../src/llm2bio/data/evidence/selected-t35.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=37)
