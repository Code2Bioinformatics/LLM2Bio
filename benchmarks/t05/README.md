# T05 | Match H&E to expression

Use one breast section per call. Supply data.rgb as an ordered list of H x W x 3
integer RGB crops (0-255). For each crop supply four same-section candidates
in data.profiles, ordered A-D. Each row contains eight standardized expression
modules in recipe.MODULES order. Construct a row by averaging log1p counts
per 10,000 across the circular region, averaging genes per module and then
standardizing each module across all regions in the section. Keep the true
region's letter in reference.answers. Supply prediction.rankings as complete
four-letter permutations. Missing or malformed rankings raise ValueError.
Accuracy and mean reciprocal rank weight each question equally within
the section. The [T05 study](../../docs/inputs/t05/) averages top-1 accuracy equally across patients.

The [Visium data](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE351843)
provided six sections selected for both tertiary lymphoid structures and
ordinary lymphoid aggregates. The experiment used 16 disjoint expression
regions per section
(radius 3.5 array pitches, at least 30 spots), three random distractors per
question and balanced correct positions. Square H&E crops could overlap,
and candidates could recur. The study compares module-profile retrieval
with ridge regression trained on image color and texture from the other
five patients. That control ranked candidates by cosine similarity.
Other comparisons included top-15 gene lists, chance and darkness.

This portable module version takes preassembled candidates. Its darkness
control compares negative brightness with mean epithelial and immune signal
minus adipose signal. It estimates scale from supplied options including
repeats and resolves ties alphabetically. Use multiple windows for contrast.
Keep this task separate from T17, which shares images. The evaluation measures
matching within a section. The example uses synthetic data.
