# Synthetic recipes from the first edition

For all **38 current tasks**, browse the [study inputs](../docs/inputs/) and
[paired scores](../docs/results-38.csv). Run `llm2bio verify --edition selected`
to recompute those scores offline.

These 23 synthetic recipes test the prediction and scoring software. Each turns
observations into a question and evaluates a structured answer. Some recipes use
numeric arrays, cover a secondary experiment or implement a simpler control.
The [first-edition methods](../reports/METHODS.md) and [results](../reports/RESULTS.md)
describe the original studies. Run `llm2bio verify --edition paper` to check them.

## Run one case

From the repository root with Python 3.11+ and the project dependencies installed,
run the following in Python. Replace t03 in both places to change tasks.

```python
import json
from pathlib import Path
from benchmarks.t03 import recipe

case = json.loads(Path("benchmarks/t03/example.json").read_text(encoding="ascii"))
question = recipe.prepare(case["data"])
print(json.dumps(question, allow_nan=False, indent=2))

for answer in (case["prediction"], recipe.baseline(case["data"])):
    metrics = recipe.score(case["reference"], answer)
    print(json.dumps(metrics, allow_nan=False))
```

Only the returned question belongs in a model request. The recipe makes no
request itself. Keep the reference and example prediction separate. The local
baseline takes the input data directly and produces an answer in the same
format as a prediction. Inputs are task-specific. Check the task page for
units, ordering, required fields and handling of invalid answers.

## Task index

The middle column describes the evaluation selected for the release. The
last column describes what `baseline(data)` actually computes. For T08 and
T14 the release compares two inputs to the same reader.

| Task | Released evaluation | Portable control |
| --- | --- | --- |
| [T01](t01/) | Exact recovery-day order from section maps | Rank by differences between hemispheres |
| [T02](t02/) | Rank single cells by sampling day | Marker-weighted stage estimate |
| [T03](t03/) | Layer agreement after registering real section pairs | Grid search and local refinement |
| [T04](t04/) | Agreement of cortical polygons with annotated layers | Equal-depth bands oriented by MBP |
| [T05](t05/) | Match an H&E window to one of four expression profiles | Match stain darkness to a cellularity score |
| [T06](t06/) | Classify islet cells with four hormones masked | Highest mean marker score |
| [T07](t07/) | Estimate circular phase against FUCCI fluorescence | Circular average of module peaks |
| [T08](t08/) | Distinguish tertiary lymphoid structures from ordinary aggregates with and without H&E | Seven-spot B-cell signal |
| [T09](t09/) | Rank clones by later monocyte fraction from one early cell | Contrast two marker panels |
| [T10](t10/) | Estimate RNA direction against a terminal-cell displacement proxy | Bin scaled unspliced minus spliced values |
| [T11](t11/) | Choose which gene in each pair has stronger layer association in other donors | Mean Moran's I on discovery sections |
| [T12](t12/) | Rank genes by time effects in held-out donors | Discovery time effect size |
| [T13](t13/) | Predict five RNA localization patterns against consensus labels | Geometric occupancy rules |
| [T14](t14/) | Assign spot layers from the same table with and without section maps | Strongest eligible marker module |
| [T15](t15/) | Recover both adjacent section pairs in a set of four | Minimize bidirectional registration costs |
| [T16](t16/) | Choose the segmentation with higher adjusted Rand index against manual labels | Choose the smoother partition |
| [T17](t17/) | Estimate relative gene expression from H&E windows | Stain darkness for each gene |
| [T18](t18/) | Reconstruct hidden atlas masks at known positions | Interpolate signed distance fields |
| [T19](t19/) | Estimate intermediate spatial distributions from endpoint maps | Linear interpolation by default, endpoint mean with `method="mean"` |
| [T20](t20/) | Order all available MERFISH sections from anterior to posterior | Greedy route through density maps |
| [T21](t21/) | Allocate measured gene totals among four distinct osmFISH cells | Area or guide-gene weights in mode C |
| [T22](t22/) | Predict detection of four hidden RNAs without bin totals | Guide-gene rankings or reference rates |
| [T23](t23/) | Estimate four library fractions in artificial blood-cell mixtures | Nonnegative least squares with means, marker averages otherwise |

## Using new data

Start with the schema in the task's example. Apply any required normalization
before constructing the case. Assign opaque identifiers and shuffle items
together with their reference mapping when order is hidden. Check filenames,
coordinates, row order and metadata for unintended clues. Separate donors,
clones or sections when the scientific question requires independent samples.
Check for confounding by batch or sampling density. Interpret each score
in the context of its task.

## Extending the collection

Add a package with a documented data schema, a synthetic example, a recipe and
tests. Keep model execution outside the recipe. Define the prediction format
in the prompt and document how the reference is obtained. Include a control
that uses only observations available at inference time. Test a known answer,
a plausible error and a malformed response. Register the package in the table
and contract test. Run `python -m pytest -q benchmarks` from the repository root
to check the local tests and JSON round trips for both answer paths.
