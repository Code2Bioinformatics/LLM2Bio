# T35 · Double-positive sort events

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t35) · [Data source](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE135382) · [Attribution](../../../SOURCES.md)

**Which sorting events fall in the double-positive gate given marker counts at equal sequencing depth?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Table | 12 sorting events | PIC-seq, 48 events in replicate 4 |

## Depth-matched marker counts

1. **Prepare the data.** Subsample the recorded PIC-seq profiles to 700 counts per event. Retain six T-cell markers and six antigen presentation or myeloid markers. Prepare means from the labeled events in replicate 1.
2. **Build the input.** Put means for the three sorting gates above a table of anonymous events. Use the same 12 columns, including zeros. Hide gate labels for the query rows.
3. **Request a prediction.** Estimate the probability that each event came from the TCRb+ CD11c+ double-positive gate. Use integers from 0 to 100.
4. **Score the output.** Use the recorded gate as the binary label. Calculate AUROC across 48 events in replicate 4.

## Try the English example

Send [prompt.txt](prompt.txt). Keep the response and evaluation files separate. Run `python scripts/pack_input.py t35` from the repository root to package the input.

**796 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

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
<summary>See the model response from the study</summary>

Event Q01 · probability in percent · `Q01,36`

The response comes from the research session. We [adapted the instructions](../) for the English example.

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

## Full evaluation

| Method | AUROC ↑ |
|:---|---:|
| Generalist model | 0.8932 |
| Scrublet | 0.7934 |

Scrublet 0.2.3 used 1,433 eligible wells without labels. The generalist model saw labeled gate means from replicate 1.

The score measures agreement with the sorting gate. Physical contact and signaling would require separate evidence. A separate evaluation in replicate 2 yielded an AUROC of 0.8837.

Run `llm2bio verify t35` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[Scrublet](https://doi.org/10.1016/j.cels.2018.11.005) · Local package run

Scrublet estimates technical doublets. The measured outcome here is membership in the double-positive sorting gate, and only the generalist model received labeled gate means.

[Score evidence](../../../src/llm2bio/data/evidence/t35-model.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=37)
