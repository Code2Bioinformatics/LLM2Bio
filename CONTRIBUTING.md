# Add a task

A task is a Python recipe with four functions. The [virtual-cell example](examples/virtual_cell.py)
uses a synthetic signal forecast to demonstrate the contract. Run it with
`python examples/virtual_cell.py` after installing this repository.

1. Choose a biological question, the unit of evaluation and a primary endpoint.
   Describe how an outcome was measured, whether it is a proxy and what a reader may see.
2. Make a new package under `benchmarks/tNN/`. Include `__init__.py`, `recipe.py`,
   `example.json`, `README.md` and `test_recipe.py`. Check the [task index](docs/task-index.csv)
   before assigning a number. T24 through T33 already have handbook results.
   A recipe implementing an existing task should use that task's ID.
   Built-in tasks are discovered automatically. Local prototypes can use a separate
   `Registry` without editing installed files.
3. Implement `prepare(data)` to return only `prompt` and `inputs`. Build the output
   from explicitly selected fields. Hold back identifiers, labels, answer keys and
   filenames that reveal the target. Include units and the prediction schema.
4. Implement `baseline(data)` using the allowed information. If training labels or
   target density are available, define a separate condition and document it.
   Implement `score(reference, prediction)` using the same scorer for both paths.
   Return finite JSON. Reject malformed shapes, invalid ranges and missing predictions.
5. Supply a small synthetic example with `data`, `reference` and `prediction`.
   Test correct and malformed predictions, ties, missing data and input leakage.
   Include coordinate conventions or biological ordering assumptions where relevant.
6. Run `python -m pytest -q` and `llm2bio demo tNN`. Record a real experiment
   separately. Adding a recipe must never create a scientific result automatically.

## Evidence for a new experiment

Freeze the sampling manifest, permitted features, input rendering, prompt, model
identifier, comparison methods and scoring rule before collecting answers.
Split at the relevant biological unit. Store predictions apart from raw measurements.
Preserve failed attempts and distinguish post hoc analyses from planned tests.

Publish only material that can be shared. Do not upload tokens, personal paths,
individual donor identifiers, original controlled-access data or chat histories.
Use English throughout the repository. Include links to the original data, the
task definition and the reference method. Document any mismatch with published
experiments instead of importing an incompatible score.

The [paper catalog](src/llm2bio/data/results.json) preserves the original comparisons.
The [handbook](src/llm2bio/data/handbook.json) reuses those records where possible
and names a separate evidence file for each new or revised comparison. Keep archived
evidence intact. After editing the catalog, run `llm2bio verify` and
`llm2bio verify --edition handbook`, then use `python scripts/sync_results.py`
to refresh the public tables and web data.
