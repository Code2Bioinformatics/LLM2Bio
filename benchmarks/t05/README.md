# T05 | Match H&E to expression

Use one breast section per call. Supply data.rgb as an ordered list of H x W x 3
integer RGB crops (0-255). For each crop supply four same-section candidates
in data.profiles, ordered A-D. Each row contains eight standardized expression
modules in recipe.MODULES order. Construct a row by averaging log1p counts
per 10,000 across the circular region, averaging genes per module and then
standardizing each module across all regions in the section. Keep the true
region's letter in reference.answers. Supply prediction.rankings as complete
four-letter permutations. Missing or malformed rankings raise ValueError.
Accuracy and mean reciprocal rank weight each question equally.

The [Visium study](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE351850)
provided six sections selected for both TLS and ordinary lymphoid aggregates.
The experiment used 16 non-overlapping expression windows per section
(radius 3.5 array pitches, at least 30 spots), three random distractors per
question and balanced correct positions. Candidates could recur. It compared
top-15 genes with module profiles, chance, darkness and leave-one-patient-out
ridge regression on image color and texture.

This portable module version takes preassembled candidates. Its darkness
control compares negative brightness with mean epithelial and immune signal
minus adipose signal. It estimates scale from supplied options including
repeats and resolves ties alphabetically. Use multiple windows for contrast.
Keep this task separate from T17, which shares images. Same-section matching
does not establish cross-patient retrieval. The example is synthetic only.
