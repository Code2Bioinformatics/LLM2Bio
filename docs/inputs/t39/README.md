# T38 · Ion direction from spatial RNA

Gallery T38 corresponds to study T39 in the manuscript and data files.

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t39) · [Data source](https://doi.org/10.5281/zenodo.17246900) · [Attribution](../../../SOURCES.md)

**Which mass peaks rise or fall between neighboring brain regions?**

Mouse brain, 61 block pairs and 3 peaks · Table · 12 directed pairs and 73 examples

## RNA differences and paired ion examples

1. **Prepare the data.** Register spatial RNA and MALDI measurements by block. Average log1p RNA panel values per 10,000 counts. Divide each destination-minus-origin change by its development root mean square.
2. **Build the input.** Provide RNA panel definitions, signed associations and 73 paired examples. A six-row gap separates development and test regions. Give only RNA changes for the randomly oriented query pairs.
3. **Request a prediction.** Write U or D for each of three mass peaks to indicate whether relative intensity rises or falls at the destination.
4. **Score the output.** Average recall of the two directions within each peak. Average those balanced accuracies over three peaks and two complete readings of the same 61 pairs.

## Try the example

Send [prompt.txt](prompt.txt). Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **6,461 text tokens** using `o200k_base`. The archived text for this example contains 6,461. Both counts exclude images and chat formatting.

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
<summary>Reveal the recorded model response</summary>

Pair E01 · three peak directions · `E01,U,U,U`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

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

## Evaluation across the study

| Macro balanced accuracy ↑ | Value |
|:---|---:|
| Generalist model | 0.64813684 |
| Tangram | 0.63116612 |

Tangram used absolute RNA profiles for 146 reference and 122 test blocks and measured reference ion levels.

The three peak identities are unconfirmed. The original brain panel uses 61 pairs. On the second panel the same input scored 0.6065. Transfer to kidney used a separate comparison.

Selected on the original three-peak mouse brain panel, averaging both complete readings. Other peak panels and tissues are separate tests.

Run `llm2bio verify t39 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[Tangram](https://doi.org/10.1038/s41592-021-01264-7) · Local transfer adaptation

Tangram transferred ion levels between blocks. Its primary fit scored 0.6312 on the original panel and 0.5552 on the second.

[Score evidence](../../../src/llm2bio/data/evidence/selected-t39.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=40)
