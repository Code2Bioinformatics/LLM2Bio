# Contributing to LLM2Bio

Start with the biological question and the evidence the model may use. A [study](docs/inputs/) pairs a prediction with an evaluation on measured data. A [teaching recipe](benchmarks/) demonstrates an interface with synthetic data. You can contribute to either independently.

## Design a study

1. **Define the target.** Name the biological unit, outcome, prediction horizon and metric. Describe how the reference was measured and whether it is a proxy. For example, [T02](docs/inputs/t02/) compares cell scores with collection day.
2. **Specify the input.** List visible measurements, preprocessing, reference examples, coordinates and units. Give the exact response format. Keep target labels, revealing filenames and comparison outputs outside the model input.
3. **Compare representations.** To test a display change, keep cases, values, order, instructions and scoring fixed. Label added markers, tissue context, microscopy or reference profiles as additional information. Record any other changes between conditions.
4. **Separate exploration and validation.** Record the sampling plan, input conditions, model identifier when available, prompt, comparator and metric. For a held-out test, freeze the protocol before examining validation results. Split by donor, section, field or clone as the question requires. Identify reused samples and decisions informed by scores.
5. **Keep the evidence.** Save predictions, comparison outputs and targets separately. Retain the condition records, including repetitions, incomplete runs and exclusions, with a reason for each exclusion. Specify how ties, missing predictions, repeated readings and groups contribute to the reported metric.

The [study methods](reports/METHODS.md) and [representation analyses](reports/REPRESENTATIONS.md) give worked examples. Document which data each comparison used, including training labels and external references. Distinguish an independently computed comparison from a value quoted from a paper.

## Create a study entry

Use English for public documentation, prompts, labels and code comments. Credit the original dataset and reference method in [SOURCES.md](SOURCES.md). Share data according to its terms. Exclude credentials, local paths, identifiable donor records, controlled-access material and private conversations.

| Component | What to provide |
|:---|:---|
| [Task catalog](src/llm2bio/data/selected.json) | Public ID, source evidence ID, question, sample, input description, visibility rules, requested answer, score, metric direction, control and data sources |
| [Example input](docs/inputs/) | A prompt in `tNN/prompt.txt`, optional `01.png`, `02.png` and so on in reading order, and a separate `response.txt` |
| [Score evidence](src/llm2bio/data/evidence/) | De-identified predictions, targets or sufficient contributions, aggregation, units, group sizes and SHA-256 digests. If the control has a different file, specify its metadata and checksum separately. |
| [Representation conditions](reports/representations.csv) | Input condition, performance, metric direction and link to the study. Include all eligible conditions and document the summary rule. |
| [Controls](reports/controls.csv) | Comparison method, score, available information and any alternative comparison used to assess sensitivity |

Use lowercase `tNN` for directories, commands and catalog IDs. The public [task index](docs/task-index.csv) runs from T01 to T38. Add a new representation of an existing task under its existing ID. Before adding a task, check [ID mappings](src/llm2bio/selected.py) to avoid reusing a source alias. Keep the public sequence, array order and illustrated guide pages aligned.

Record image dimensions, file hashes and prompt text counts in the catalog’s `packet` field. Count the English prompt alone with `o200k_base`. Document translations, redactions or single-page excerpts. Keep the response from the study separate from any new response to an adapted example. The [input packager](scripts/pack_input.py) includes the prompt and images alone.

## Try a teaching recipe

With Python 3.11 or newer, run the following from the repository root. Choose a new output directory for each example.

```sh
python -m pip install -e ".[test]"
llm2bio list --recipes
llm2bio demo t14
python examples/read_one.py t14 runs/t14
llm2bio score t14 runs/t14/reference.json runs/t14/example_answer.json
llm2bio baseline t14 runs/t14/data.json
```

Send just `runs/t14/question.json` to a reader. To score its prediction, save the response as a separate JSON file and replace the example answer path in the scoring command. The demo uses a fixed synthetic answer and makes no model calls.

For a new recipe, see [T14](benchmarks/t14/) and the [virtual-cell example](examples/virtual_cell.py). A local prototype can register a `Recipe` with its own `Registry`. The built-in registry discovers packages under `benchmarks/tNN/` with `__init__.py`, `recipe.py` and `example.json`. Include a README and tests.

| Function | Contract |
|:---|:---|
| `prepare(data)` | Build `prompt` and `inputs` from explicitly permitted fields. |
| `baseline(data)` | Predict from the information available to the comparison method. |
| `score(reference, prediction)` | Apply the same rule to model and comparison predictions. Check shapes, ranges and missing values. Return finite JSON. |
| `example()` | Supply synthetic `data`, `reference` and `prediction`. The built-in loader reads these from `example.json`. |

## Check a contribution

Run the generators when study inputs or scores change. They refresh the task pages, score tables and browser data from the catalog.

```sh
python scripts/sync_inputs.py
python scripts/sync_results.py
```

Then run the checks.

```sh
python scripts/sync_inputs.py --check
python scripts/sync_results.py --check
llm2bio verify
python -m pytest -q
```

Test invalid predictions, ties, aggregation and information leakage. Check that the input ZIP contains no answers. For a new task, update the gallery, guide, poster, README, metadata and public task count together. Label each illustration as a model input, prediction, reference measurement or demonstration. Include the affected task IDs, scientific rationale and verification results in the pull request.
