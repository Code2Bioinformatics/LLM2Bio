# T15 | Recover close pairs and serial order

The original study used eight human DLPFC Visium sections from two donors
in the [spatial cortex dataset](https://pmc.ncbi.nlm.nih.gov/articles/PMC8095368/).
The [section pair design](https://academic.oup.com/bioinformatics/article/37/22/4216/6299384)
gives two pairs per donor. Adjacent sections are 10 micrometers apart and
the gap between pairs is about 300 micrometers.

Each anonymous section is a list of tissue spots with six numbers per row
`[x, y, g1, g2, g3, g4]`. Coordinates increase rightward and downward.
Use the same four markers and intensity scales across sections. The study
used MBP, CUX2, PCP4 and RELN, the first four unique genes in a fixed
panel with at least 1% pooled detection. Divide log1p counts per 10,000 by the pooled per-gene
99.5th percentile (floor 0.01) and clip to [0,1]. This uses all eight
sections for preprocessing. Supply these intensities yourself.

This portable reference uses sorted spot tables in place of four-panel
images. Only send `prepare(data)` to a reader. The small synthetic
`example.json` checks the interface and carries no study results.
Malformed or incomplete predictions raise `ValueError`.

## One question

Supply four sections in `data` keyed by anonymous letters A through D.
Randomize letters independently of specimen order before calling
`prepare`. Each tissue bounding box is centered at (500,500) and scaled
isotropically to a long side of 940. A prediction includes two two-letter
strings in the list `pairs` and a four-letter string `order`. Each field
must use A through D exactly once.

Set `reference.order` from the recorded within-donor sequence after
mapping to the displayed letters. Positions 1-2 and 3-4 are close pairs.
The reference order is relative to the recorded sequence for each donor.
`score` reports three binary indicators.

- `pair_success` requires both pairs, ignoring pair and member order.
- `full` compares the complete order allowing overall reversal.
- `consistent` compares reported pairs with the two ends of the
  reported order, independently of correctness.

The primary endpoint was mean pair success across the first presentation
per donor. Two further permutations per donor assessed sensitivity to
letter assignment and do not increase the biological sample size.
Uniform guesses succeed with probability 1/3 for pairing and 1/12 for
complete order. The adapter scores one presentation at a time.

## Control

`baseline(data)` averages the two directional registration costs for
each of six unordered pairs using the [T03 density grid](../t03/README.md)
on the normalized coordinates. It minimizes the sum of within-pair costs,
then bridge cost between the middle sections, then alphabetical order.
This portable implementation shares T03's optimizer differences. Similar
shapes or repeated expression patterns can make the bridge ambiguous,
even with the right pairing.
