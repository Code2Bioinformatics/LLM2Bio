# How LLM2Bio evaluates biological predictions

[38 task inputs](../docs/inputs/) · [Results by task](RESULTS.md) · [Representation studies](REPRESENTATIONS.md) · [Data sources](../SOURCES.md)

What can a generalist model infer from a figure or table? Which features of the data help it answer a biological question? LLM2Bio examines both questions across 38 tasks, from recognizing individual cells to reconstructing tissue volumes.

## Study design

| Step | Procedure |
| --- | --- |
| Prepare the evidence | Define the biological target, identify the cases to score and set aside their answers. Transform the measurements into images, tables or both. Describe any reference examples that the model can see. |
| Obtain a prediction | The model interprets the assigned material and returns a direct answer, such as a label, a ranking, a set of coordinates or a numerical forecast. The protocol withholds the scoring key and prohibits feedback on answer accuracy. |
| Score the answer | Check the response format and apply the task's decoding rule. Compare the prediction with the withheld measurements, annotations or proxy target. |
| Compare on matched cases | Evaluate the model and the comparison method on the same cases with the same metric. Document the information available to each. |

We used **GPT-6.3-Astra** in OpenAI Codex as the principal model. We supplied a question, a guide to the input and an answer format. The model could refine its own prompts. During prediction, the protocol prohibited web search, consulting the source dataset, calling specialist models and using existing analysis software or scripts to generate answers. The model worked without task-specific training or a dedicated bioinformatics agent. Preprocessing, descriptive statistics, visualization, scoring and the comparison methods ran separately.

The model followed task instructions in a shared workspace. Some sessions covered multiple questions. The records omit exact model checkpoint identifiers for some readings, including RNA direction experiments.

## Biological data representations

A representation determines which measurements the model can see and how it can relate them. We distinguish six types of comparison.

| Comparison | What changes | Example |
| --- | --- | --- |
| Representation | The same measurements appear in another form. | [T12](../docs/inputs/t12/) shows the daily expression and detection values in a table and adds curves to make patterns over time visible. |
| Ablation | Removing one source of information tests its contribution. | [T31](../docs/inputs/t31/) compares motion with and without microscopy on the same 60 pairs, keeping the reversed A/B labels and page layout fixed. |
| Repeatability | The model interprets the same observations again. | [T34](../docs/inputs/t34/) uses the same embryo pair for each reading of the regional maps. |
| Extension | The experiment adds information or tests the approach in a new setting. | [T21](../docs/inputs/t21/) expands the guide panel from eight genes to 29 and adds a spatial reference drawn from 302 other cells. |
| Diagnostic control | A simple rule tests whether a particular cue can explain the result. | [T01](../docs/inputs/t01/) tests whether sorting by cell count recovers the section order. |
| Baseline comparison | Another method addresses the same biological target. | [T14](../docs/inputs/t14/) compares the model with a logistic classifier trained on labeled spots from a separate donor. |

A switch from a list of abundant transcripts to a marker panel can change the gene identities, the number of features and their scale together. The [paired analysis](REPRESENTATIONS.md) separates these comparisons from tests that hold the evidence fixed.

In [T02](../docs/inputs/t02/), we tested two representations developed on H9 cells in a separate differentiation study. Among 384 cells, marker bars and a smoothed module table gave Kendall’s τ-b of 0.7294 and 0.7671 against sampling day. An exploratory comparison on the same 384 cells added individual marker traces and daily profiles from 32 other donors and yielded 0.7841. Smoothing used the unlabeled validation population.

## Task-level summaries

The [representation table](representations.csv) contains **143 complete input conditions** for the reported endpoints. Thirteen tasks contribute one condition and 25 contribute multiple conditions. Within each task, we scored each condition on the same targets with the same metric. The [task table](../docs/results-38.csv) reports the model’s `max(score)` for higher-is-better metrics and `min(score)` for lower-is-better metrics across those conditions. These summaries describe performance on the cases used to explore the inputs. Testing whether a representation generalizes requires holding it fixed and evaluating it on separate samples.

The pair `task` and `condition` identifies a row. The `in_summary` flag links one complete condition to its task page, including when two conditions have the same score. Experiments on other samples, alternative endpoints and additional diagnostics stay separate from this calculation.

### Examples of matched controls and extensions

| Scientific question | Design and interpretation |
| --- | --- |
| [T06 · Which genes make a cell recognizable?](../docs/inputs/t06/) | With four hormone genes hidden, the model identified 53 of 96 islet cells from lists of abundant transcripts and 95 from a 32-marker panel. Shuffling the marker columns and removing the group labels and means preserved all 96 predictions. The task metric is macro F1 across four cell types. |
| [T35 · Do marker counts identify double-positive sorting events?](../docs/inputs/t35/) | The study defined AUROC on 48 events from replicate 4. The Scrublet baseline used 1,433 unlabeled wells and the same 48 scoring targets. The model received labeled reference means from replicate 1. |
| [T21 · How much spatial information is available?](../docs/inputs/t21/) | The model and ridge regression both received pooled target counts for 217 bins. The model had 29 guides and a reference drawn from the same section. Ridge regression used eight guides and cell area with each spatial band held out in turn. |
| [T36 · Does an extra assay change boundary predictions?](../docs/inputs/t36/) | The study measured orientation accuracy in two sets of 64 tonsil boundaries. Adding six antibody channels corrected four predictions and introduced four errors. Both conditions scored 100 of 128, so the table reports the one requiring fewer assays. The Seurat baseline transferred antibody levels from another section. |
| [T38 · Can RNA predict the direction of ion intensity changes?](../docs/inputs/t38/) | Two peak panels used the same 61 block pairs. On the panel defined by measurement reliability, the planned primary comparison tested a table augmented with statistics and nearby examples against a compact table (0.5945 and 0.5524). The task table reports the exploratory comparison on the panel defined by RNA associations in the reference region, using 73 labeled examples (0.6481) and Tangram (0.6312). Each model score averages two complete readings. |
| [T34 · Do maps help predict regional RNA change?](../docs/inputs/t34/) | The fly study defined mean cosine across 36 regions and a control based on unspliced RNA residuals. The first map reading scored 0.3348. In the repeatability experiment, two map readings averaged 0.2860 and two table readings averaged 0.0836. |
| [T37 · How predictable is the next fluorescence measurement?](../docs/inputs/t37/) | On 32 complete tracks in recording 233, the planned primary comparison carried the last value forward (MAE 177.2461). The task table compares the model (94.7917) with linear extrapolation (101.7356), another control specified in the same design. Eligibility based on past observations alone defines a separate sample. |

## Comparison methods

The [comparison table](controls.csv) gives each method's inputs and training information. The comparisons for T01, T04, T17, T20 and T23 were exploratory controls. We did not specify them in advance.

Paired scores can reflect differences in available evidence as well as differences in methods. In [T10](VELOCITY.md), both methods were scored on the same 145 cells against the same eight-dimensional displacement proxy. The model saw spliced expression for 16 genes and an atlas of 3,392 other cells. Deterministic scVelo used rounded spliced and unspliced measurements for eight genes on each of four pages. A separate analysis used the full library and rescaled the velocity components.

The sensitivity analysis holds the model scores fixed. Fourteen tasks use a stronger numerical comparator from the available local comparisons. The other 24 retain the same method. For a metric where larger values are preferable, the gap is the model score minus the comparator score. For an error or distance, the sign is reversed. Positive gaps favor the model.

In [T27](../docs/inputs/t27/), the model and gene-wise ridge regression used the displayed reference populations. A reference based on measurements of the target cell type in other donors yielded a lower error than either method. The unit of biological replication also matters. Multiple cells from one section share a tissue source, and repeated readings measure variation on the same sample.

## Reproducibility

After installing the package, inspect a task and verify its paired score or check all 76 scores.

```bash
llm2bio inputs t10
llm2bio verify t10
llm2bio verify
```

The [input examples](../docs/inputs/) show how to construct a question. English editions may translate instructions or show one page of a longer session. The response files preserve answers from the research sessions.

The `summary_evidence` and `comparison_evidence` columns point to [score contributions](../src/llm2bio/data/evidence/) relative to this directory. The verifier checks file hashes and recalculates both task scores from individual contributions or saved group summaries. The other representation and sensitivity rows provide numerical comparisons at their recorded precision. Repeating model inference or fitting a comparator requires the corresponding study inputs and protocol.
