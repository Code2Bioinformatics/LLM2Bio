# Synthetic teaching recipes

The 23 recipes in this directory show how to prepare a question, keep its
answer key separate and score two predictions. Each example uses synthetic
data and a fixed answer. The commands run offline and make no model calls.

The [38 research tasks](../docs/inputs/) use study data. A shared task ID
identifies the question, but the data, presentation, comparison method and
metric can differ. For example, [the T18 recipe](t18/) interpolates counts
in a small grid. [The T18 study](../docs/inputs/t18/) scores the overlap of
reconstructed brain regions with reference masks.

## Run a teaching example

From the repository root, use Python 3.11 or newer.

```sh
python -m pip install -e .
llm2bio list --recipes
llm2bio demo t14
```

The demo prints the question, the score for a fixed example answer and the
score for a local baseline. To inspect the files separately, run
[read_one.py](../examples/read_one.py) with a new output directory.

```sh
python examples/read_one.py t14 runs/t14
llm2bio score t14 runs/t14/reference.json runs/t14/example_answer.json
llm2bio baseline t14 runs/t14/data.json
```

Send only `question.json` to a reader. Keep `data.json`, `reference.json` and
`example_answer.json` separate. To score a new prediction, save the response
as JSON and replace the example answer path in the scoring command.

## Recipe index

Each link opens the recipe, its schema and its example. The last column
describes what `baseline(data)` does with the bundled `example.json`.

| Recipe | Question in the synthetic example | Local baseline |
|:---|:---|:---|
| [T01](t01/) | Order three sections by recovery time | Rank sections by left–right differences in expression |
| [T02](t02/) | Rank cells by developmental stage | Average stage positions using marker scores as weights |
| [T03](t03/) | Align a transformed copy of a spot map to the original | Search a grid of transformations and refine the fit |
| [T04](t04/) | Trace layer boundaries as polygons | Draw equal-depth bands and use MBP to orient them |
| [T05](t05/) | Rank four RNA profiles for each tissue image | Match stain darkness to a cellularity score |
| [T06](t06/) | Assign an islet cell type from marker expression | Choose the largest mean marker score |
| [T07](t07/) | Estimate circular cell-cycle phase from RNA | Take a weighted circular mean of marker peak positions |
| [T08](t08/) | Score sites for tertiary lymphoid structures | Rescale the B-cell signal in a seven-spot neighborhood |
| [T09](t09/) | Estimate each clone’s later monocyte fraction | Contrast two marker panels across the early cells |
| [T10](t10/) | Predict a signed RNA change vector for each query cell | Bin the difference between scaled unspliced and spliced counts |
| [T11](t11/) | Score genes for layer association and compare pairs | Compute Moran’s I on neighboring spots |
| [T12](t12/) | Rank genes by time dependence | Compute the fraction of variance explained by time |
| [T13](t13/) | Score five patterns of RNA localization | Measure occupancy and proximity to cell and nuclear boundaries |
| [T14](t14/) | Assign layers to marked spots | Choose the strongest marker module among the allowed layers |
| [T15](t15/) | Pair and order four sections | Minimize registration costs measured in both directions |
| [T16](t16/) | Choose the segmentation closer to the reference | Count how often neighboring spots agree |
| [T17](t17/) | Predict relative RNA levels from image crops | Use the same stain-darkness score for every gene |
| [T18](t18/) | Fill in counts on missing planes at known depths | Interpolate counts between neighboring planes |
| [T19](t19/) | Estimate expression rates given cell counts on the hidden days | Interpolate rates by elapsed time |
| [T20](t20/) | Put density maps in anatomical order | Try greedy paths from every start and orient the shortest by area |
| [T21](t21/) | Divide pooled gene counts among four cells | Weight the shares by guide-gene counts |
| [T22](t22/) | Estimate detection probabilities for hidden RNAs | Convert guide-gene weights to probabilities |
| [T23](t23/) | Estimate four library fractions in a pooled sample | Fit nonnegative least squares to reference means |

## Use a recipe in Python

```python
from llm2bio import tasks

recipe = tasks.get("t03")
case = recipe.example()
question = recipe.prepare(case["data"])
print(question)

for answer in (case["prediction"], recipe.baseline(case["data"])):
    print(recipe.score(case["reference"], answer))
```

When adapting an example, check the recipe’s units, row order and expected
answer shape. Keep labels and revealing metadata out of the question.
If the design calls for independent samples, split by donor, clone, section
or field before preparing reference and evaluation data.

[virtual_cell.py](../examples/virtual_cell.py) registers a synthetic
forecasting task with its own registry. The [contributing guide](../CONTRIBUTING.md)
explains how to add a recipe and its tests. To check the bundled recipes,
install the test dependencies with `python -m pip install -e ".[test]"` and
run `python -m pytest -q benchmarks`.

## Inspect the research tasks

By default, `llm2bio list`, `llm2bio inputs`, `llm2bio results` and
`llm2bio verify` cover all 38 research tasks. Verification recomputes scores
from saved evidence. See the [study methods](../reports/METHODS.md),
[paired results](../reports/RESULTS.md) and [data credits](../SOURCES.md).
