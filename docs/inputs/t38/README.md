# T38 · Ion direction from spatial RNA

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t38) · [Data source](https://doi.org/10.5281/zenodo.17246900) · [Attribution](../../../SOURCES.md)

**Can RNA differences between neighboring brain regions predict which mass-spectral peaks rise or fall?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Table | 12 directed pairs and 73 examples | Mouse brain, 61 block pairs and 3 peaks |

## RNA differences and paired ion examples

1. **Prepare the data.** Register spatial RNA and MALDI measurements by block. For each spot, take log1p of each RNA panel total per 10,000 counts. Average over spots in a block. Scale each destination-minus-origin change by its root mean square across the 73 examples.
2. **Build the input.** Show RNA panel definitions, signed associations and 73 pairs with measured peak directions. A six-row gap separates reference and test regions. Randomly orient query pairs and show their RNA differences with ion measurements hidden.
3. **Request a prediction.** Write U or D for each of three mass peaks to indicate whether relative intensity rises or falls at the destination.
4. **Score the output.** Average recall for increases and decreases within each peak. Average those balanced accuracies across three peaks and two complete readings of the same 61 pairs.

## Try the English example

Send [prompt.txt](prompt.txt). Keep the response and evaluation files separate. Run `python scripts/pack_input.py t38` from the repository root to package the input.

**6,461 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

**Query table excerpt** · The full table is in the prompt.

| edge | Neuron | Excit | Inhib | Striatum | Myelin | Astro |
|---|---|---|---|---|---|---|
| E01 | +1.85 | +1.58 | +1.63 | +2.04 | -2.11 | +0.80 |
| E02 | +0.07 | +0.24 | +0.99 | +0.99 | +2.53 | +1.07 |
| E03 | +0.65 | +1.05 | -0.33 | -0.10 | -0.83 | -0.97 |
| E04 | +0.84 | -0.44 | +0.40 | +0.03 | -1.87 | +1.03 |
| E05 | +0.79 | +0.56 | -0.33 | -0.15 | +0.22 | +1.09 |
| E06 | +0.21 | -1.09 | +0.87 | +0.22 | -0.95 | +0.26 |

<details>
<summary>See the model response from the study</summary>

Pair E01 · three peak directions · `E01,U,U,U`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
edge,P1,P2,P3
E01,U,U,U
E02,D,D,D
E03,D,U,U
E04,U,U,U
E05,U,U,U
E06,U,U,U
E07,D,D,D
E08,D,U,U
E09,D,D,D
E10,D,U,D
E11,U,D,U
E12,D,D,D
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Macro balanced accuracy ↑ |
|:---|---:|
| Generalist model | 0.6481 |
| Tangram | 0.6312 |

Tangram used absolute RNA profiles for 146 reference and 122 test blocks and measured ion levels in the reference blocks.

The three peaks have unconfirmed chemical identities. Both readings use the same 61 pairs. The model scored 0.6065 on a second brain panel using the same representation. A kidney transfer test used a separate comparison.

Run `llm2bio verify t38` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[Tangram](https://doi.org/10.1038/s41592-021-01264-7) · Local transfer adaptation

Tangram transferred ion levels between blocks using absolute RNA profiles. The generalist model saw signed RNA differences and 73 labeled pairs. Tangram scored 0.6312 on the main brain panel and 0.5552 on a second panel.

[Score evidence](../../../src/llm2bio/data/evidence/t38-model.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=40)
