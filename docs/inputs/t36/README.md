# T36 · Protein orientation across a boundary

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t36) · [Data source](https://www.10xgenomics.com/datasets/visium-cytassist-gene-and-protein-expression-library-of-human-tonsil-with-add-on-antibodies-h-e-6-5-mm-ffpe-2-standard) · [Attribution](../../../SOURCES.md)

**Which side of the tissue boundary has the stronger PD-L1 × PD-1 orientation?**

Tonsil, 128 boundaries in one section · Image + table · Eight boundaries with four strips each

## Twelve RNA maps and aligned histology

1. **Prepare the data.** Orient each boundary as Ao, Ai, Bi, Bo. Ai and Bi meet in the center. Each strip covers eight measured spots. Keep individual spot values unsmoothed and pool RNA counts per million by strip.
2. **Build the input.** Give one full-section map and aligned enlargements per gene, a matching H&E sheet and an exact RNA table. Hide all antibody measurements.
3. **Request a prediction.** Score the chance that PD-L1 on Ai times PD-1 on Bi exceeds the opposite product. Report pA and a separate inner-versus-outer probability pInner from 0 to 100.
4. **Score the output.** For pA, choose the more likely orientation and give half credit at 50. Compare with measured antibody products at 128 disjoint sites. The model got 100 right and Seurat got 98. The primary score excludes pInner.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **1,423 text tokens** using `o200k_base`. The archived text for this example contains 1,324. Both counts exclude images and chat formatting.

[![CD274](01.png)](01.png)

*Preview of 01.png · CD274*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | CD274 | 1280 × 874 |
| [02.png](02.png) | PDCD1 | 1280 × 874 |
| [03.png](03.png) | CD3D | 1280 × 874 |
| [04.png](04.png) | CD4 | 1280 × 874 |
| [05.png](05.png) | TRAC | 1280 × 874 |
| [06.png](06.png) | CXCL13 | 1280 × 874 |
| [07.png](07.png) | MS4A1 | 1280 × 874 |
| [08.png](08.png) | CD79A | 1280 × 874 |
| [09.png](09.png) | CD68 | 1280 × 874 |
| [10.png](10.png) | CD14 | 1280 × 874 |
| [11.png](11.png) | CD163 | 1280 × 874 |
| [12.png](12.png) | KRT5 | 1280 × 874 |
| [13.png](13.png) | H&E | 1488 × 1432 |

<details>
<summary>Reveal the recorded model response</summary>

Boundary Q1 · pA and pInner · `Q1,32,70`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
id,pA,pInner
Q1,32,70
Q2,62,35
Q3,80,31
Q4,36,55
Q5,65,41
Q6,87,14
Q7,10,26
Q8,61,23
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Accuracy ↑ | Value |
|:---|---:|
| Generalist model | 0.78125000 |
| Seurat | 0.76562500 |

Seurat transferred measured antibody levels from 284 reference strips to 512 test strips using RNA anchors.

This uses one section. The endpoint concerns the orientation of a protein product, without evidence of causal signaling.

The RNA and H&E design tied the design with extra protein measurements. This version uses fewer assays.

Run `llm2bio verify t36 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[Seurat](https://doi.org/10.1016/j.cell.2019.05.031) · Local anchor transfer

Seurat uses reference antibody measurements. The selected reader also saw histology. CellChat scored 0.6289 using RNA.

[Score evidence](../../../src/llm2bio/data/evidence/selected-t36.json) · [Reference data](https://www.10xgenomics.com/datasets/gene-protein-expression-library-of-human-tonsil-cytassist-ffpe-2-standard) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=38)
