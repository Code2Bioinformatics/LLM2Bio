# Methods and supplementary results

[Results by task](RESULTS.md) · [Full-precision scores](../docs/results.csv) · [Data sources and references](../SOURCES.md)

| Family | Evaluations |
| --- | --- |
| Time | [T01 Sections](#t01-section-time-ordering) · [T02 Cells](#t02-single-cell-time-ordering) · [T07 Cell cycle](#t07-cell-cycle-phase) · [T10 RNA direction](#t10-rna-direction-proxy) |
| Space | [T03 Registration](#t03-section-registration) · [T04 Segmentation](#t04-cortical-domain-segmentation) · [T13 RNA localization](#t13-subcellular-rna-localization) · [T15 Neighbors](#t15-neighbor-pair-recovery) · [T16 Quality control](#t16-segmentation-quality-control) · [T20 Serial ordering](#t20-serial-section-ordering) |
| Multimodal | [T05 Retrieval](#t05-histology-to-expression-retrieval) · [T08 Lymphoid structures](#t08-lymphoid-structure-detection) · [T14 Spot layers](#t14-spot-layer-assignment) · [T17 Histology](#t17-expression-from-histology) |
| Cell identity | [T06 Cell types](#t06-cell-type-annotation) · [T09 Clone bias](#t09-clone-fate-bias) · [T23 Mixtures](#t23-cell-mixture-proportions) |
| Gene selection | [T11 Spatial variation](#t11-spatially-variable-genes) · [T12 Temporal variation](#t12-temporally-variable-genes) · [T22 Detection](#t22-masked-gene-detection) |
| Reconstruction | [T18 Known-order volumes](#t18-known-order-3d-reconstruction) · [T19 Dynamics](#t19-spatial-dynamics) · [T21 Super-resolution](#t21-expression-super-resolution) |

## How to read the comparisons

Each section describes one comparison in the release. The **reader** is a multimodal language model asked to predict from a specified table, image or combination of the two. The evaluation protocol withheld the answer key and instructed the reader to work from the supplied material. Some tasks supplied biological priors, possible classes, examples or aggregate measurements. The saved inputs document those choices. They cannot establish what the model encountered during pretraining or guarantee isolation across every reading.

The [results table](RESULTS.md) pairs the reader with a comparator on the same cases. The comparator may use training labels, a different representation or extra information. T08 and T14 compare two inputs to the reader. T01 and T16 include controls designed to expose shortcuts. Several comparisons were added after earlier results were available. The sections below distinguish these from the original tests. Differences across metrics, samples and supervision preclude a common performance ranking.

### Units, uncertainty and verification

The unit used to compute a score can differ from the unit of biological replication. For example, T18 averages five anatomical regions in one atlas. Repeated presentations measure sensitivity to ordering and reading variation. They add no new tissue. A *new* cell, gene or clone is distinct from its pilot counterpart, but can come from the same donor, experiment or study. The reported 95% resampling intervals describe sensitivity to the named blocks or items with predictions held fixed.

Run `llm2bio verify` to recompute the two selected scores for each task from the released contributions. Some files contain class codes, ranks or individual errors. Others contain scores already aggregated by patient, section, pattern or gene. Verification checks those calculations and file integrity. It does not repeat model inference, refit controls or reconstruct the secondary analyses below. The portable examples use synthetic cases.

Scores generally appear to four decimal places. We retain additional digits for close comparisons and distinguish identical predictions from identical aggregate scores. Lower values are preferable for the errors in T07 and T23 and the distance in T19. Higher values are preferable for the other selected endpoints.

## T01 Section time ordering

Five [ARTISTA](../SOURCES.md#artista) axolotl forebrain sections contained 46,189 retained cells, one section per recovery day at days 2, 5, 10, 15 and 20. The reader saw shuffled maps of seven expression modules spanning 24 genes. The maps showed smoothed local means per cell with a common scale for each module. Dates and cell totals were hidden.

**Exact order** required all five positions to be correct. The reader recovered the sequence in **1 of 3** presentations (0.3333) and placed 27 of 30 cross-day pairs correctly. Sorting by increasing cell count recovered the full sequence. The reported **3 of 3** (1.0000) for this post hoc diagnostic repeats that single ordering across presentations.

With cell positions alone, the reader recovered 3 of 3 orders. With numerical summaries of the two hemispheres, it recovered 0 of 3. A follow-up fixed each section at 6,500 plotted points. Exact recovery was 1 of 5 at a common physical scale, 2 of 5 after matching bounding boxes and 0 of 5 with equal-area silhouettes. These changes affected several visual cues together. The sequence cannot separate recovery day from differences in tissue extent, cutting plane or batch.

## T02 Single-cell time ordering

An initial screen on 180 H9 cells selected the revised display (C07). Its internal check on 578 other H9 cells used neighborhoods that crossed the split. The reported comparison uses a separate [human endoderm differentiation cohort](../SOURCES.md#differentiation) of 3,072 cells from 64 donors across four sampling days. Discovery and validation each contained 32 donors and shared no differentiation experiments. Three cells per day per validation donor yielded 384 scored cells from eight experiments. The reader received the order of four biological stages and a numerical scale, with no cell-specific day or donor labels.

The revised table summarized four groups of eight markers. It paired expression percentiles averaged over the cell and its 14 nearest neighbors with the fraction of markers detected in that cell. The neighborhood used 20 principal components from 1,500 highly variable genes. All 384 scored cells borrowed expression from unscored cells in the 1,536-cell validation set. This transductive design assumes access to an unlabeled target cohort.

**Kendall's τ-b** against sampling day was **0.7671417912575378** for C07 and **0.7851380689051471** for the first principal component of highly variable genes. A late-minus-early marker contrast set the component's sign. Resampling the eight experiments gave a 95% interval of −0.0436 to 0.0026 for the difference.

The planned comparison was with the earlier 16-gene display (C00), which scored 0.72941889. The paired improvement was 0.03772290, with a 95% interval of 0.0178 to 0.0623. A smoothed rule using the earlier marker set scored 0.7671664269332441, very close to C07. Marker selection, smoothing and presentation changed together. Sampling day provides an ordinal reference for differentiation. Individual cells were never followed over time.

## T03 Section registration

The reader estimated rotation, uniform scale and translation from four-gene maps of paired [human dorsolateral prefrontal cortex (DLPFC) sections](../SOURCES.md#human-cortical-sections). Two donors contributed three pairs each. Four pairs were consecutive sections and two spanned larger gaps. The grid search aligned spot density and marker intensity maps, then refined the transformation locally.

**Layer agreement** was the fraction of labeled spots in the moving section whose nearest labeled neighbor in the fixed section had the same annotation. The six pair scores received equal weight, covering 25,229 moving-section spots. Agreement was **0.8394** for the reader, **0.7686** for grid search and 0.6608 without alignment. The reader-minus-grid difference was −0.0010 on consecutive pairs and +0.2147 across larger gaps.

Layer agreement allows positional errors within a layer. In six separate tests with transformed copies of the same section, exact inverse transformations were available. Mean root mean squared displacement error was 1.5580 for the reader and 0.000388 for grid search in display coordinates.

## T04 Cortical domain segmentation

Each of eight DLPFC sections from the two T03 donors appeared as a panel of smoothed principal components and marker maps. The reader drew a polygon per supplied class. One donor had seven possible classes including white matter, the other five. All 33,317 tissue spots contributed to the input. Scoring retained 33,086 labeled spots, including uncovered spots as a separate predicted class.

**Adjusted Rand index** measures agreement between partitions independently of the names assigned to the regions. The mean over sections was **0.6192** for the polygons and **0.5448** for a follow-up Ward clustering control. The control applied additional smoothing to the displayed features and constrained merges to a spatial neighbor graph. The original panel-based k-means scored 0.4748.

The polygon score exceeded the Ward score on seven sections. One large reversal left the second donor's mean at 0.5909 for polygons and 0.6086 for Ward. The known class vocabulary and class count limit conclusions about discovering unfamiliar tissue domains.

## T05 Histology to expression retrieval

Six [breast Visium sections](../SOURCES.md#breast-visium), one per patient, met the requirement for both types of immune annotation used in T08. Each provided 16 windows with disjoint circular expression regions. The 96 regions covered 3,604 distinct spots. Given a hematoxylin and eosin (H&E) image, the reader ranked four candidate profiles drawn from the same section. Each candidate had eight expression module scores standardized within the section.

**Top-1 accuracy** averaged over patients was **0.5625** (54/96) for the reader and **0.4583** (44/96) for ridge retrieval. The supervised control learned to predict module scores from image features using the other five patients and ranked candidates by cosine similarity. Random selection gives 0.25.

Replacing module summaries with lists of the 15 most abundant genes yielded 36/96 correct with the images and option positions held fixed. Candidates could recur across questions. The result measures a four-way choice within a section, with no test of retrieval across patients. T17 reuses these windows.

## T06 Cell-type annotation

The [human islet test](../SOURCES.md#human-islets) sampled 24 cells per class across alpha, beta, delta and pancreatic polypeptide cells. These 96 cells were distinct from the pilot cells but shared all 17 represented donors. The reader saw standardized expression for 32 prespecified markers grouped by class, with group means. Four hallmark hormone genes were masked. Unlabeled normalization used the full 1,600-cell cohort.

**Macro F1** was exactly **0.9895788102475032** for both the reader and the supervised nearest-centroid classifier. The classifier fitted class centroids without the test donor. Every prediction matched between methods, including the single alpha cell assigned to the pancreatic polypeptide class. Accuracy was 95/96, or 0.98958333, which rounds to the same four digits as macro F1.

Removing group names and means and reordering the markers left all 96 reader predictions unchanged. A separate input listing the 20 most abundant unmasked genes gave 53/96 correct. The balanced sample measures agreement with expression-derived annotations. Its class frequencies differ from those in the source cohort.

An additional test on 256 individual cells from the four blood libraries used in T23 scored 255/256 for the reader and 254/256 for logistic regression. The target was the enriched library of origin. These cells were separate from both the reference profiles and the mixtures in T23.

## T07 Cell-cycle phase

The reader estimated phase from five expression values and the mean intensity and detection fraction of each of four cell-cycle modules. The test used 16 new induced pluripotent stem cells per donor from the same six donors as the pilot. Paired [FUCCI fluorescence](../SOURCES.md#fucci) supplied the reference angle. The phase convention and five original markers came from this cohort.

**Circular mean absolute error** uses the shorter distance around a unit circle. Mean error was **0.1747** turns for the expanded RNA panel and **0.1379** for circular ridge regression. The regression fitted sine and cosine of the reference phase using the other five donors. With only the five original genes, the reader's error was 0.1714 turns.

In a follow-up on the same cells, eight mean profiles from labeled phase intervals in the other donors reduced reader error to 0.1536. These examples supplied supervision. A distance-weighted circular average of their phase midpoints yielded 0.1526.

## T08 Lymphoid structure detection

Four patients outside the two-patient pilot contributed 37 centers annotated as tertiary lymphoid structures and 37 annotated as ordinary immune aggregates. Both inputs showed eight expression modules at the center and across neighborhoods of 7 and 19 spots. One input added a corresponding H&E image. The reader scored each center on a scale of 0 to 100.

**Area under the receiver operating characteristic curve (AUROC)** was calculated within each patient and averaged equally. The mean was **0.6772** with the image and **0.6635** with expression alone. Two of four patients showed a positive difference. The paired 95% patient bootstrap interval for the mean difference was −0.0176 to 0.0450.

Neighborhoods could overlap, and expression was standardized across the section. This comparison concerns discrimination between two selected immune findings. The balanced sample cannot estimate screening performance in unselected tissue.

## T09 Clone fate bias

The [LARRY hematopoiesis study](../SOURCES.md#larry) linked early cells to later members of the same clone by barcode. The reader saw 14 expression values from one undifferentiated day-2 cell per clone. The target was the observed monocyte fraction among monocyte and neutrophil descendants pooled across days 4 and 6. Eligible clones had at least five such descendants.

**Spearman's ρ** on 96 clones outside the 72-clone pilot was **0.4340** for the reader and **0.4007** for ridge regression fitted on 203 other eligible clones. Both used the same single-cell panel. The paired 95% clone bootstrap interval for the difference was −0.0273 to 0.1058.

Showing all early clone members as an average, along with detection rates and clone size, yielded 0.4442. Only 29 of 96 clones supplied more than one early cell. The endpoint reflects the sampled composition of a clone. The fate of the individual cell used as input remains unobserved.

## T10 RNA direction proxy

The [mouse pancreas data](../SOURCES.md#mouse-pancreas) contained 3,696 dissociated cells without tissue coordinates. Of 193 eligible pre-endocrine cells, 48 belonged to the pilot and 145 formed the reported subset. The reader assigned a direction score from −2 to 2 for each of eight anonymous genes. A post hoc revision displayed smoothed spliced and unspliced measurements, each scaled by its gene-specific mean across the full cohort.

**Mean cosine similarity** compared each eight-dimensional prediction with a displacement toward a nearby alpha or beta terminal population in standardized spliced-expression space. The revised reader scored **0.1781** and a scaled ordinary least-squares residual scored **0.2442**. The earlier percentile table scored −0.0150 on the same 145 cells. The revision changed the visible fields and instructions along with scaling. A five-level rule applied to the revised table scored 0.1971, and a constant positive vector scored 0.2083. Input and target share spliced expression. Even a positive cosine can reflect the population's overall direction.

Two separate checks used different targets.

| Check | Reference | Mean cosine |
| --- | --- | --- |
| 48 simulated states across four trajectories | Known analytic derivative | Revised table 0.4863, earlier table 0.6089 |
| 96 blocks from one spatial MPSTA section | Relative unspliced excess in a held-out molecular split | Count table 0.5041, input-split residual 0.5500 |

Only the simulation supplies a known derivative. The spatial split tests repeatability within one section. Neither empirical dataset directly measures future RNA expression.

## T11 Spatially variable genes

Two DLPFC sections from one discovery donor supplied 128 genes, excluding all 48 pilot genes. Within each of four expression strata, 16 pairs were matched on mean expression and detection frequency. The reader saw anonymous maps for each gene on both sections and curves showing how much variation remained after smoothing at different spatial scales.

The target was the larger **layer effect** in two other donors, using the 33,086 labeled spots from T04. For each gene and validation section, η² was the fraction of expression variation explained by the annotated layers. Four sections contributed equally per donor, followed by equal weighting of the two donors. The reader selected the higher-scoring gene in **47/64** pairs (0.734375). Six-neighbor Moran's I on the discovery sections selected it in **49/64** (0.765625).

A rule based on the mean fraction of standard deviation retained after smoothing also scored 49/64. It disagreed with Moran's I on 18 pairs. The two validation donors themselves favored the same gene in only 39/64 pairs. Layer association captures one form of spatial variation and can miss spatial patterns unrelated to cortical depth.

## T12 Temporally variable genes

The same 32 discovery donors and 32 validation donors as in T02 contributed 12 cells per donor per day. The reader saw daily means, standard deviations and detection fractions of log-normalized single-cell expression in the discovery donors. Gene names were hidden. An initial test of donor summaries on 96 genes yielded a rank correlation of 0.8321. The follow-up below repeated that panel alongside 96 additional genes sampled by expression stratum.

The target used a different scale. For each validation donor and day, counts were summed over cells, library-normalized and log-transformed. After subtracting each donor's mean, the time effect was the between-day sum of squares divided by the total remaining sum of squares. **Spearman's ρ** compared each predicted ranking with this validation ranking.

| Discovery input or control | First 96 genes | Second 96 genes |
| --- | ---: | ---: |
| Reader with single-cell summaries | 0.8678 | **0.8437** |
| Reader with donor summaries | 0.8370 | 0.8091 |
| Reader with both summaries | 0.8574 | 0.8163 |
| Single-cell η² computed directly | 0.8740 | **0.8521** |

For the second panel, the reader using single-cell summaries and the direct calculation each recovered eight of the validation top ten. The paired 95% gene resampling interval for their correlation difference was −0.0289 to 0.0095. Candidate genes changed between panels, while the donors stayed fixed. This is an effect-size ranking with no causal labels or gene-level false discovery guarantees.

## T13 Subcellular RNA localization

The [Bento consensus table](../SOURCES.md#bento) contained 403 annotated rows. Collapsing duplicate platform, cell and gene combinations with agreeing annotations left 380 views across 30 cells. MERFISH contributed 216 views and seqFISH+ contributed 164. The reader saw 2D RNA positions and outlines of each cell and nucleus, with no platform or gene identifiers.

Scores of at least 50 on a 0 to 100 scale selected any combination of five patterns. These described enrichment at the cell membrane, in the cytoplasm, in the nucleus or near the nuclear envelope, and absence of a clear spatial preference. **Macro F1** averaged the five separate binary F1 scores over the pooled views. The reader scored **0.6557** and an unweighted logistic classifier using geometric features scored **0.6964**. The classifier held out all genes of one cell at a time.

The reader matched the entire annotated label set in 202/380 views. Its macro F1 was 0.6429 on MERFISH and 0.5454 on seqFISH+. Class frequencies varied by platform, and multiple genes shared a cell. This evaluation measures agreement with selected consensus annotations given existing boundaries.

Deduplication applied to the annotation keys. The maps retained 24,485 molecular records at 24,452 distinct positions within the cell-gene views. Separate molecules can coincide in a 2D projection, so a shared coordinate alone cannot identify a duplicate measurement. Collapsing coincident points in a sensitivity check left the displayed maps unchanged and yielded 0.6945 for the refitted geometry classifier.

## T14 Spot layer assignment

Eight DLPFC sections from the two T04 donors supplied four labeled spots per available class. Four sections had seven classes and four had five, yielding 192 spots. Both conditions used identical text containing coordinates, local and neighboring expression for eight genes, seven module scores and the available class names. The image condition also showed whole-section principal component and module maps with the targets marked.

**Section macro F1** averaged F1 over the classes available in each section, then averaged the eight sections equally. The reader scored **0.8043** with the maps and **0.6739** with the table alone. Of the 192 spots, 35 were correct only with the map and eight only with the table alone. The number correct rose from 129 to 156. Seven sections had a positive difference. Among the 46 spots with at least one differently labeled neighbor, the count correct changed from 25 to 29.

In the earlier study of 112 spots from another donor, local expression yielded 0.4939 and an expanded display yielded 0.7162. That study changed several input features together. A logistic regression trained on those 112 spots scored 0.5522 on the 192-spot test. The paired comparison here holds the table fixed. The map adds tissue outside the measured neighborhoods, so the gain may reflect additional information as well as visual presentation.

## T15 Neighbor pair recovery

Each of two DLPFC donors supplied four shuffled sections containing two consecutive pairs separated by a larger gap. From anonymous four-gene maps, the reader returned two disjoint pairs and a complete sequence. Grid matching minimized the total bidirectional registration cost of the pairs before connecting them into a sequence.

**Perfect pairing** required both pairs to be correct, ignoring their order and the order within each pair. On the first shuffle per donor, the reader and grid matching both scored **2/2 (1.0)**. For the full order, allowing global reversal, both scored **1/2**. They made the same within-pair reversal in the other sequence.

The same physical orders recurred in two additional shuffles per donor. Those presentations tested repeatability on two sets of sections. They do not increase the number of donors or establish absolute anatomical direction.

## T16 Segmentation quality control

Two questions per T04 section each showed expression maps and two candidate segmentations. Both candidates came from smooth spatial distortions of the reference labels. Their adjusted Rand indices differed by at least 0.08, while their fractions of same-class neighbor links differed by at most 0.002.

**Pair accuracy** counted choices of the candidate with the higher adjusted Rand index against the hidden annotation. The reader selected it in **13/16** cases (0.8125). Choosing the smoother map succeeded in **8/16** (0.5000) by construction. Each section contributed one case favoring and one case disfavoring that rule.

The design tests whether the reader can distinguish specified synthetic errors when smoothness is nearly matched. It gives no estimate of the frequency or detectability of errors from a segmentation pipeline applied to new tissue.

## T17 Expression from histology

The reader saw the same 96 H&E windows as in T05 without expression candidates. It predicted relative expression of eight genes representing epithelial, stromal, immune and adipose signals. The source images provided windows 49 to 141 pixels across. Targets were means of log-normalized spot expression within the circular regions. The square image windows could include context beyond those regions.

**Pearson's r** was calculated across the 16 windows for each patient and gene. The score averaged the eight genes within each patient and then the six patients equally. The reader scored **0.5754**. A follow-up Extra Trees regressor trained on image features from the other five patients scored **0.4848**. The original ridge control scored 0.4579.

Reducing each window to 25 × 25 pixels before display yielded 0.4764. The 95% patient bootstrap interval for the difference between the original and reduced images was −0.0202 to 0.2044. The endpoint measures within-patient covariation and leaves absolute count calibration untested.

## T18 Known-order 3D reconstruction

One [Allen Mouse Brain CCFv3](../SOURCES.md#allen-mouse-brain-ccfv3) annotation volume supplied 129 planes at 0.1 mm spacing. Order, orientation and spacing were known throughout. Seventeen labeled anchors spaced 0.8 mm apart defined 16 intervals containing seven hidden planes each. T20 supplied no ordering information.

The reader first predicted the 16 midpoints from paired anchor maps and row intervals on a 20 × 57 half-brain grid. The follow-up used both anchors and the estimated midpoint to predict the other six planes per interval, three at a time. The decoder expanded the grid, mirrored the hemispheres and clipped each internal mask to the predicted brain outline. All 112 hidden planes in the direct condition came from reader predictions. An earlier hybrid method used the same 16 midpoints and interpolated the other 96 planes.

**Internal Dice** pooled voxel counts over the 112 hidden planes separately for each region, then averaged the five Dice coefficients equally. The regions were the olfactory areas, striatum, hippocampal formation, thalamus and cerebellum. Dice equals twice the overlap divided by the sum of predicted and reference volumes. The anchors contributed no score.

| Reconstruction | Mean internal Dice | Whole-brain Dice |
| --- | ---: | ---: |
| Direct reader masks | **0.858275765105744** | 0.9678957832 |
| Signed distance fields, absent region set to −6 voxels | **0.8581592395807199** | 0.9686376183 |
| Signed distance fields, default absent-region value | 0.8503899629 | 0.9686376183 |
| Reader midpoints plus interpolation | 0.8674592112 | 0.9692623804 |

The internal difference of **+0.0001165255** against the −6 sensitivity control changed sign when assessed on the whole-brain outline. Leaving out one interval at a time gave eight positive and eight negative internal differences. Both the handling of absent structures and the selected endpoint matter in this single atlas.

A separate [mouse brain MERFISH experiment](../SOURCES.md#mouse-brain-merfish) estimated cell density on 15 hidden sections per mouse with 16 known anchors each. Mean Jensen–Shannon distances for the two mice were 0.2335 and 0.2172 for the reader, compared with 0.2432 and 0.2392 for linear interpolation. These are distributions of retained cells on prealigned sections. The experiment did not evaluate registration from raw images or reconstruction of individual cells.

## T19 Spatial dynamics

The five ARTISTA sections from T01 were mapped separately to 16 × 8 grids in relative coordinates. Only days 2 and 20 were visible. For each of four channels, the reader received endpoint maps and tables and estimated normalized spatial distributions on days 5, 10 and 15. The three hidden sections contained 27,205 cells. The channels represented cell density and three marker-group signals derived from those cells.

**Jensen–Shannon distance** is the square root of the base-2 Jensen–Shannon divergence. Averaging the 12 day-by-channel distances equally gave **0.28415239242475837** for the reader and **0.283858906620581** for the unweighted mean of the endpoint distributions. The reader's distance was higher by 0.0002934858. Linear interpolation weighted by day yielded 0.2984.

Among all six assignments of predicted frames to the three hidden dates, the correct assignment ranked **fourth** by mean distance. None of the three predictions was individually closest to its intended date. A low distributional distance can coexist with poor timing.

A follow-up estimated relative expression per cell for the three marker groups. Multiplying by **measured intermediate cell counts at scoring time** gave mean distances of 0.1524 when the reader saw only the endpoints and 0.1361 when it also saw the intermediate counts. Using predicted counts instead gave 0.2964 for the endpoint-only reader.

The follow-up assessed timing by root mean squared error of expression rates in 83 grid cells with at least 20 observed cells on each hidden day. The correct assignment ranked second in all three endpoint-only readings and first in all three readings with measured intermediate counts. Linear interpolation also ranked the correct assignment first. That diagnostic changes both the scoring rule and, in the latter condition, the information available. A single section per day in relative coordinates cannot reveal individual cell trajectories or physical displacement.

## T20 Serial section ordering

Two mice from the [MERFISH study](../SOURCES.md#mouse-brain-merfish) contributed 147 and 66 available sections. The reader ordered the anonymized, preoriented density maps twice per mouse from different shuffles. The reference was the published section sequence. A follow-up control built a path through normalized density maps using multiple nearest-neighbor starts and local path improvements. It used the smaller endpoint area to infer direction.

**Directional Kendall's τ** was averaged across shuffles within each mouse and then equally across mice. The reader scored **0.9903** and the path heuristic **0.7332**. A stricter test required two consecutive available sections to remain adjacent in the correct direction.

| Sections | First shuffle τ | Strict neighbors retained | Second shuffle τ | Strict neighbors retained |
| ---: | ---: | ---: | ---: | ---: |
| 147 | 0.9901 | 83/146 | 0.9879 | 79/146 |
| 66 | 0.9907 | 51/65 | 0.9925 | 52/65 |

All three shuffles of an earlier 15-section subset per mouse were ordered correctly. None of the four full sequences was exact. The high overall rank correlation conceals local errors. Missing sections in the source series also limit the physical interpretation of adjacency.

## T21 Expression super-resolution

The selected test used one [osmFISH section](../SOURCES.md#osmfish) from mouse somatosensory cortex. The 4,839 valid records included 476 pairs with identical coordinates, area and all 33 gene counts. Keeping one record per coordinate left 4,363 locations. Rebuilding the 40 µm square grid yielded 217 bins with exactly four locations each, or 868 locations. The earlier 233-bin pilot contained 932 records at 848 distinct coordinates. The revised test retained 180 bins, added 37 and collected new predictions throughout.

For each bin the reader saw four measured totals for *Gad2*, *Aldoc*, *Plp1* and *Tbr1*, plus local positions, areas and eight other genes at every location. The reader assigned four nonnegative weights per target. Rescaling each weight vector to its known total enforced conservation. Ridge regression used area and the eight guide genes, with one of five contiguous spatial bands held out at a time. Its predictions were also rescaled to the observed totals.

**Squared-error reduction** was computed per gene as `1 − SSE(prediction) / SSE(equal split)`, with each sum taken over the 868 locations. Averaging the four reductions gave **0.4902** for the guided reader and **0.5436** for spatially blocked ridge regression. The reader using positions and area without guide genes scored 0.0640. Allocating in proportion to area scored 0.2204.

An additional reference summarized target means and detection frequencies by area quartile at the other 3,495 locations in the same section. Adding this table yielded 0.5179 for the reader. Ridge regression fitted on the individual reference records yielded 0.5490. The test assumes measured totals and known locations. It cannot establish recovery of unknown cells or boundaries.

On the 180 bins common to both versions, the guided reader's score changed from 0.4427 to 0.4754. On those same 720 locations, T22 detection AUROC changed from 0.7294 to 0.7645. New shuffles and fresh readings accompanied the removal of duplicate coordinates, so deduplication alone cannot explain the differences.

Earlier tests used different units. Across 60 ARTISTA bins divided into 240 subregions, mean squared-error reduction was 0.1719 and rose to 0.3938 with measured subregion cell counts. In 72 breast Visium spot pairs, 166 of 288 module comparisons had unequal counts. Mean patient-level direction accuracy on those comparisons was 0.5599 for the reader and 0.5977 for ridge regression. Neither experiment contributes to the osmFISH score.

## T22 Masked gene detection

The same 868 osmFISH locations as in T21 were shuffled individually. The reader saw area and eight guide-gene counts. The four target counts and their bin totals were hidden. A positive label meant that the assay detected at least one molecule of the target at that location.

**Macro AUROC** averaged the four gene-specific AUROCs equally. The reader scored **0.7604**, spatially blocked logistic regression **0.7686** and ranking by area alone 0.7518. Mean prevalence was 0.8698. Only 20 of 868 locations were negative for *Tbr1*.

The same-section reference table described in T21 raised reader AUROC to 0.7821. Treating the reader's scores divided by 100 as probabilities, mean Brier error fell from 0.1964 to 0.0883. Logistic regression using the 3,495 individual reference records reached 0.8024 AUROC and 0.0846 Brier error. Ranking and probability calibration answer different questions. Nondetection can reflect measurement limits, and this single section supplies no cross-animal test.

## T23 Cell mixture proportions

Four enriched [peripheral blood mononuclear cell libraries](../SOURCES.md#purified-blood) supplied B cells, monocytes, helper T cells and natural killer cells. The test summed measured counts from 1,680 distinct cells into 120 artificial mixtures. Each combination of pool size (8 or 20 cells) and symmetric Dirichlet concentration (0.5 or 3) contributed 30 mixtures. The reference fractions used the actual numbers of cells drawn from each library.

The reader saw the pool size, 23 marker counts and four mean profiles from separate subsets of 512 reference cells per library. A follow-up Poisson fit used the same rounded means and constrained the four estimated source counts to sum to the known pool size. The original nonnegative least-squares fit normalized the solution after fitting. Both reader conditions returned integer counts summing to the pool size in all 120 cases.

**Proportion RMSE** takes the square root after averaging squared errors over all four fractions and all 120 mixtures. This gives each mixture equal weight regardless of its size.

| Method | Proportion RMSE |
| --- | ---: |
| Reader with reference means | **0.06892024** |
| Reader without reference means | 0.07632510 |
| Original nonnegative least squares | 0.09018813 |
| Post hoc Poisson fit with fixed pool size | **0.08522330** |
| Integer Poisson fit with fixed pool size | 0.08896102 |

In 5,000 paired bootstrap samples stratified by size and concentration, the 95% interval for the reader with reference means minus the fixed-size continuous Poisson fit was −0.02806 to −0.00522. For the same reader with versus without reference means it was −0.01468 to +0.00018. The reader with references recovered all four counts exactly in 39/120 mixtures. Integer constraints affect exact recovery, so the comparison uses proportion error.

Each source corresponds to a different enriched library. Library effects and cell identity are therefore confounded. The resampling intervals describe these constructed mixtures and exclude variation across new libraries or tissues. The experiment estimates cell-source fractions in artificial pools and provides no direct validation on spatial tissue mixtures.
