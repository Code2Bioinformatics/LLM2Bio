# Results across 38 biological tasks

[Model inputs](../docs/inputs/) · [Full-precision scores](../docs/results-38.csv) · [Methods](METHODS.md) · [Data sources](../SOURCES.md)

## What does a map add?

Where do 192 spots in human brain tissue fall across six cortical layers and the underlying white matter? We gave the model a table of local RNA measurements, then paired the same table with a map of gene expression across the section. We withheld the layer labels. With the map, the model improved on [7 of 8 sections](../src/llm2bio/data/evidence/t14.json). Mean macro F1 rose from **0.6739** to **0.8043**.

The table answers a related question for T14. How well did a logistic classifier perform with local measurements alone? It scored 0.5522 on the same spots.

## Task scores

Open a task ID for the input, evaluation design and data source. Each number links to the evidence used to compute it. The arrow shows whether higher (↑) or lower (↓) values indicate better performance.

Both methods in a row address the same cases. Their inputs and training data can differ. In T10, scVelo used RNA measurements from the cells on the page. The generalist used spliced RNA and a coexpression atlas. In T31, the generalist received microscopy images and motion histories, while logistic regression used motion alone. The [methods](METHODS.md) explain how the study summarizes experiments with multiple representations.

| Task and sample | Model input | Metric | Model | Comparison | Comparison method |
|:---|:---|:---|---:|---:|:---|
| [T01](../docs/inputs/t01/) Section time ordering<br>ARTISTA, 5 sections | Cell-density maps without gene labels | Exact order ↑ | [1.0000](../src/llm2bio/data/evidence/t01-model.json) | [1.0000](../src/llm2bio/data/evidence/t01.json) | Count order |
| [T02](../docs/inputs/t02/) Single-cell time ordering<br>Cuomo iPSCs, 384 cells | Marker traces with day references | Kendall tau-b ↑ | [0.7841](../src/llm2bio/data/evidence/t02-model.json) | [0.7851](../src/llm2bio/data/evidence/t02.json) | HVG PC1 |
| [T03](../docs/inputs/t03/) Section registration<br>DLPFC, 6 section pairs | Four landmark maps per section | Layer agreement ↑ | [0.8394](../src/llm2bio/data/evidence/t03.json) | [0.7686](../src/llm2bio/data/evidence/t03.json) | Grid search |
| [T04](../docs/inputs/t04/) Cortical domain segmentation<br>DLPFC, 8 sections | RGB composites and marker maps | Adjusted Rand index ↑ | [0.6192](../src/llm2bio/data/evidence/t04.json) | [0.5448](../src/llm2bio/data/evidence/t04.json) | Smoothed Ward |
| [T05](../docs/inputs/t05/) Histology to expression retrieval<br>Breast Visium, 96 windows | H&E with four RNA candidates | Top-1 accuracy ↑ | [0.5625](../src/llm2bio/data/evidence/t05.json) | [0.4583](../src/llm2bio/data/evidence/t05.json) | Ridge retrieval |
| [T06](../docs/inputs/t06/) Cell-type annotation<br>Xin islets, 96 cells | Ungrouped marker table | Macro F1 ↑ | [0.9896](../src/llm2bio/data/evidence/t06.json) | [0.9896](../src/llm2bio/data/evidence/t06.json) | Nearest centroid |
| [T07](../docs/inputs/t07/) Cell-cycle phase<br>FUCCI, 96 iPSCs | Phase ring and 13 RNA features | Circular MAE ↓ | [0.1534](../src/llm2bio/data/evidence/t07-model.json) | [0.1379](../src/llm2bio/data/evidence/t07.json) | Circular ridge |
| [T08](../docs/inputs/t08/) Lymphoid structure detection<br>Breast Visium, 74 centers | H&E and RNA at three spatial scales | Mean AUROC ↑ | [0.6772](../src/llm2bio/data/evidence/t08-paired.json) | [0.6107](../src/llm2bio/data/evidence/t08-paired.json) | Image + RNA ridge |
| [T09](../docs/inputs/t09/) Clone fate bias<br>LARRY, 96 clones | Early clone expression and detection | Spearman rho ↑ | [0.4442](../src/llm2bio/data/evidence/t09-model.json) | [0.4007](../src/llm2bio/data/evidence/t09.json) | Ridge score |
| [T10](../docs/inputs/t10/) RNA velocity direction<br>Pancreas, 145 cells | Spliced RNA for 16 genes and a coexpression atlas | Mean cosine ↑ | [0.4470](../src/llm2bio/data/evidence/t10-model.json) | [0.1776](../src/llm2bio/data/evidence/t10-control.json) | Page-wise scVelo |
| [T11](../docs/inputs/t11/) Spatially variable genes<br>DLPFC, 64 gene pairs | Gene pairs with cortical landmarks | Pair accuracy ↑ | [0.7656](../src/llm2bio/data/evidence/t11-model.json) | [0.7656](../src/llm2bio/data/evidence/t11.json) | Moran's I |
| [T12](../docs/inputs/t12/) Temporally variable genes<br>Cuomo, 96 genes | Four-day curves and exact summaries | Spearman rho ↑ | [0.8539](../src/llm2bio/data/evidence/t12-model.json) | [0.8521](../src/llm2bio/data/evidence/t12.json) | Cell-level eta squared |
| [T13](../docs/inputs/t13/) Subcellular RNA localization<br>Bento, 380 cell–gene pairs | RNA dots and a schematic key | Macro F1 ↑ | [0.7016](../src/llm2bio/data/evidence/t13-model.json) | [0.6964](../src/llm2bio/data/evidence/t13.json) | Geometry classifier |
| [T14](../docs/inputs/t14/) Spot layer assignment<br>DLPFC, 192 spots | Full section with local RNA values | Section macro F1 ↑ | [0.8043](../src/llm2bio/data/evidence/t14-paired.json) | [0.5522](../src/llm2bio/data/evidence/t14-paired.json) | Local logistic |
| [T15](../docs/inputs/t15/) Neighbor pair recovery<br>DLPFC, 2 sets of 4 | Four anonymous marker sheets | Perfect pairing ↑ | [1.0000](../src/llm2bio/data/evidence/t15.json) | [1.0000](../src/llm2bio/data/evidence/t15.json) | Grid matching |
| [T16](../docs/inputs/t16/) Segmentation quality control<br>DLPFC, 16 comparisons | Two candidate maps beside expression | Pair accuracy ↑ | [0.8125](../src/llm2bio/data/evidence/t16.json) | [0.5000](../src/llm2bio/data/evidence/t16.json) | Smoothness |
| [T17](../docs/inputs/t17/) Expression from histology<br>Breast Visium, 96 windows | Histology windows alone | Mean Pearson r ↑ | [0.5754](../src/llm2bio/data/evidence/t17.json) | [0.4848](../src/llm2bio/data/evidence/t17.json) | Extra Trees |
| [T18](../docs/inputs/t18/) Known-order 3D reconstruction<br>Allen CCFv3, 112 planes | Ordered planes and row intervals | Internal Dice ↑ | [0.8583](../src/llm2bio/data/evidence/t18.json) | [0.8582](../src/llm2bio/data/evidence/t18.json) | Distance fields |
| [T19](../docs/inputs/t19/) Spatial dynamics<br>ARTISTA, 3 hidden days | Endpoint heatmaps and integer grids | JS distance ↓ | [0.2842](../src/llm2bio/data/evidence/t19.json) | [0.2839](../src/llm2bio/data/evidence/t19.json) | Endpoint mean |
| [T20](../docs/inputs/t20/) Serial section ordering<br>MERFISH, 213 sections | Shuffled section density sheets | Kendall tau ↑ | [0.9903](../src/llm2bio/data/evidence/t20.json) | [0.7332](../src/llm2bio/data/evidence/t20.json) | Path heuristic |
| [T21](../docs/inputs/t21/) Expression super-resolution<br>osmFISH, 217 bins | Guide maps, reference counts and bin totals | SSE reduction ↑ | [0.5760](../src/llm2bio/data/evidence/t21-model.json) | [0.5436](../src/llm2bio/data/evidence/t21.json) | Blocked ridge |
| [T22](../docs/inputs/t22/) Masked gene detection<br>osmFISH, 868 cells | Guide maps and reference detection rates | Macro AUROC ↑ | [0.8116](../src/llm2bio/data/evidence/t22-model.json) | [0.7686](../src/llm2bio/data/evidence/t22.json) | Blocked logistic |
| [T23](../docs/inputs/t23/) Cell mixture proportions<br>Zheng PBMCs, 120 pools | Pooled marker counts and source means | Proportion RMSE ↓ | [0.0689](../src/llm2bio/data/evidence/t23.json) | [0.0852](../src/llm2bio/data/evidence/t23.json) | Poisson with fixed n |
| [T24](../docs/inputs/t24/) Surface proteins from RNA<br>10x PBMCs, 96 cells | RNA heatmaps and paired distributions | Mean Spearman ρ ↑ | [0.5253](../src/llm2bio/data/evidence/t24-model.json) | [0.5105](../src/llm2bio/data/evidence/t24-control.json) | Prototype match |
| [T25](../docs/inputs/t25/) RNA–protein matching<br>10x PBMCs, 24 groups | Shuffled RNA and antibody rows | Match accuracy ↑ | [0.7708](../src/llm2bio/data/evidence/t25-paired.json) | [0.7708](../src/llm2bio/data/evidence/t25-paired.json) | Ridge matching |
| [T26](../docs/inputs/t26/) RNA from open chromatin<br>10x Multiome, 128 groups | Promoter and flank accessibility | Mean Spearman ρ ↑ | [0.5935](../src/llm2bio/data/evidence/t26-paired.json) | [0.5453](../src/llm2bio/data/evidence/t26-paired.json) | Normalized ridge |
| [T27](../docs/inputs/t27/) Blood cell responses<br>Kang, 640 values | Anonymous expression differences | RMSE ↓ | [0.1337](../src/llm2bio/data/evidence/t27-paired.json) | [0.1696](../src/llm2bio/data/evidence/t27-paired.json) | Gene-wise ridge |
| [T28](../docs/inputs/t28/) Expression signature matching<br>Open Problems, 80 records | Profile traces and sign strips | Match accuracy ↑ | [0.8750](../src/llm2bio/data/evidence/t28-model.json) | [0.8875](../src/llm2bio/data/evidence/t28-control.json) | Three-source mean |
| [T29](../docs/inputs/t29/) Clonal RNA prediction<br>LARRY, 96 clones | Early cells and a reference atlas | SSE reduction ↑ | [0.1594](../src/llm2bio/data/evidence/t29-model.json) | [0.0939](../src/llm2bio/data/evidence/t29-control.json) | Ridge regression |
| [T30](../docs/inputs/t30/) Tonsil protein mapping<br>Tonsil, 96 tissue blocks | Registered histology and RNA maps | Mean Spearman ρ ↑ | [0.6250](../src/llm2bio/data/evidence/t30-model.json) | [0.6664](../src/llm2bio/data/evidence/t30-control.json) | Coding RNA |
| [T31](../docs/inputs/t31/) Cell division forecasting<br>LFCT U87, 60 pairs | Paired microscopy and motion histories | Pair accuracy ↑ | [0.8500](../src/llm2bio/data/evidence/t31-model.json) | [0.6000](../src/llm2bio/data/evidence/t31-control.json) | Logistic regression |
| [T32](../docs/inputs/t32/) Cell cycle from microscopy<br>RPE1, 96 complete tracks | Microscopy strips with radial summaries | MAE (points) ↓ | [13.0395](../src/llm2bio/data/evidence/t32-model.json) | [12.7098](../src/llm2bio/data/evidence/t32-control.json) | Extra Trees |
| [T33](../docs/inputs/t33/) Live-seq pair ordering<br>Live-seq, 9 pair IDs | Paired columns with stage references | Pair accuracy ↑ | [1.0000](../src/llm2bio/data/evidence/t33-paired.json) | [1.0000](../src/llm2bio/data/evidence/t33-paired.json) | Stage centroid |
| [T34](../docs/inputs/t34/) Regional RNA change<br>Drosophila, 36 tissue bands | Spliced and unspliced RNA by region | Mean cosine ↑ | [0.3348](../src/llm2bio/data/evidence/t34-model.json) | [0.1831](../src/llm2bio/data/evidence/t34-model.json) | U/S residual |
| [T35](../docs/inputs/t35/) Double-positive sort events<br>PIC-seq, 48 events in replicate 4 | Depth-matched marker counts | AUROC ↑ | [0.8932](../src/llm2bio/data/evidence/t35-model.json) | [0.7934](../src/llm2bio/data/evidence/t35-model.json) | Scrublet |
| [T36](../docs/inputs/t36/) Protein orientation across a boundary<br>Tonsil, 128 boundaries in one section | Twelve RNA maps, strip counts and aligned histology | Accuracy ↑ | [0.7812](../src/llm2bio/data/evidence/t36-model.json) | [0.7656](../src/llm2bio/data/evidence/t36-model.json) | Seurat |
| [T37](../docs/inputs/t37/) Fluorescence forecasting<br>MCF7, 32 complete tracks in recording 233 | Two-reporter time series | Scaled MAE ↓ | [94.7917](../src/llm2bio/data/evidence/t37-model.json) | [101.7356](../src/llm2bio/data/evidence/t37-model.json) | Linear trend |
| [T38](../docs/inputs/t38/) Ion direction from spatial RNA<br>Mouse brain, 61 block pairs and 3 peaks | RNA differences and paired ion examples | Macro balanced accuracy ↑ | [0.6481](../src/llm2bio/data/evidence/t38-model.json) | [0.6312](../src/llm2bio/data/evidence/t38-model.json) | Tangram |

## Recompute the scores

After [installing the package](../README.md), run the first command for every task or the second for a single task.

```bash
llm2bio verify
llm2bio verify t14
```

The verifier checks file hashes and recomputes both scores from saved predictions or group contributions. It runs offline. When both scores link to the same file, that file contains both sets of contributions. When the links differ, the verifier reads the model and comparison separately.

The table rounds scores to four decimal places. In T36, for example, the model correctly identified which orientation gave the larger PD-L1 × PD-1 product at 100 of 128 tissue boundaries. Seurat identified 98. The [CSV](../docs/results-38.csv) preserves the unrounded values.
