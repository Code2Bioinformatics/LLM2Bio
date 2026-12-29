# Replay T01 section ordering

Run these commands at the repository root with Python 3.11 or later.
The replay uses the standard library and works offline.

```sh
python pipelines/sections/replay.py
python pipelines/sections/replay.py --json
python -m unittest pipelines.sections.test_replay
```

The [trial table](trials.csv) contains **145 reader responses** and **39
diagnostic rule outputs**. The script scores the recorded orders directly.
It checks the table checksum, experiment counts and validity of every
permutation. The JSON option includes individual results alongside the
condition summaries. The replay requires no images or expression matrices.

## Sources and experimental units

| Source | Stages in the study subset | Reader trials | Rule outputs |
| --- | --- | ---: | ---: |
| [Chick heart development, GSE149457](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE149457) | Days 4, 7, 10 and 14 | 30 | 5 |
| [Mouse myocardial infarction, GSE165857](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE165857) | Days 1, 3, 5 and 7 | 11 | 1 |
| [Mouse ischemic stroke, GSE233814](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233814) | Control and days 1, 3 and 7 | 56 | 26 |
| [Mouse muscle regeneration, GSE161318](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE161318) | Days 2, 5 and 7 | 11 | 1 |
| [Mouse brain aging, GSE287202](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE287202) | Postnatal day 21, 12–15 weeks and 28 months | 13 | 3 |
| [Axolotl forebrain regeneration, ARTISTA](https://db.cngb.org/stomics/datasets/STDS0000056) | Days 2, 5, 10, 15 and 20 | 24 | 3 |

## Selected reader results

| Input or change | Exact orders | Correct cross-stage pairs |
| --- | ---: | ---: |
| Chick heart marker maps | 5/5 | 30/30 |
| Chick heart outline | 0/5 | 25/30 |
| Mouse marker maps, three presentations per cohort | 12/12 | 81/81 |
| Mouse expression shuffled within sections | 3/4 | 26/27 |
| Mouse expression-matched random genes | 7/12 | 71/81 |
| Stroke with the alternate day-7 section | 0/3 | 12/18 |
| ARTISTA density maps | 3/3 | 30/30 |
| ARTISTA expression maps | 1/3 | 27/30 |
| ARTISTA hemisphere summaries | 0/3 | 15/30 |
| ARTISTA with 6,500 points per section | 1/5 | 45/50 |
| Same points with matched bounding boxes | 2/5 | 47/50 |
| Equal-area silhouettes | 0/5 | 45/50 |

The five chick sets share the day-14 section. The four mouse cohorts each
reuse their sections across displays. The three matched gene panels scored
4/4, 2/4 and 1/4. The last two panels were follow-ups. Replacing the day-7
stroke section also changed the anatomical plane. The initial replacement
and two later shuffles all placed day 7 between control and day 1.
The 42 subsequent stroke trials explored alternative displays after this
failure. They reused the same sections.

The [selected T01 comparison](../../reports/METHODS.md#t01-section-time-ordering)
uses three presentations of the ARTISTA expression maps. One diagnostic
ordering by total count recovered every date. It appears once in the CSV
and supplies the same comparison for all three presentations. All 24
ARTISTA readings use one five-section series. The 15 later trials changed
several visual cues together. Trials and pairs share biological material,
so the script keeps each experiment separate and reports no pooled success rate.

## Scoring

`display_stages` contains anonymous stage ranks in display order, starting
with A. The reader received the displays without these ranks. Each `answer`
lists all letters from earliest to latest. An exact order is nondecreasing.
Equal-stage pairs contribute to neither the numerator nor the denominator
of pair accuracy. A five-section stroke trial containing both day-7 sections
has nine eligible pairs. Six brain sections in three age groups have twelve.

For each trial, Kendall's tau-b divides correct minus inverted pairs by the
geometric mean of eligible pairs and all pairs. Spearman's rho correlates
the predicted positions with reference midranks. The output pools pair
counts within each condition and averages correlations across presentations.
Perfect stage order can still give tau-b below one when reference stages tie.
