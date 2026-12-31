# T36 · Protein orientation across a boundary

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t36) · [Data source](https://www.10xgenomics.com/datasets/visium-cytassist-gene-and-protein-expression-library-of-human-tonsil-with-add-on-antibodies-h-e-6-5-mm-ffpe-2-standard) · [Attribution](../../../SOURCES.md)

**Which orientation across a tonsil boundary gives the larger product of PD-L1 and PD-1 antibody signals?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image + table | Eight boundaries with four strips each | Tonsil, 128 boundaries in one section |

## Twelve RNA maps, strip counts and aligned histology

1. **Prepare the data.** Orient each boundary as Ao, Ai, Bi, Bo. Ai and Bi meet in the center. Each strip covers eight measured spots. Keep individual spot values unsmoothed and pool RNA counts per million by strip.
2. **Build the input.** Show a whole-section view and aligned enlargements for each gene, a matching H&E sheet and a table of rounded RNA counts per million. Hide the antibody measurements.
3. **Request a prediction.** Report pA, the probability that PD-L1(Ai) × PD-1(Bi) exceeds PD-L1(Bi) × PD-1(Ai). Also estimate pInner, the probability that the sum of both inner products exceeds the corresponding outer sum. Use 0–100 for each.
4. **Score the output.** Score pA against the larger of the two measured antibody products at each of 128 disjoint boundaries. Give half credit at 50. The model identified 100 orientations correctly and Seurat identified 98. Exclude pInner from the primary score.

## Try the English example

Send [prompt.txt](prompt.txt) and the numbered images in file order. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t36` from the repository root to package the input.

**1,423 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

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
<summary>See the model response from the study</summary>

Boundary Q1 · pA and pInner · `Q1,32,70`

The response comes from the research session. We [adapted the instructions](../) for the English example.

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

## Full evaluation

| Method | Accuracy ↑ |
|:---|---:|
| Generalist model | 0.7812 |
| Seurat | 0.7656 |

Seurat used RNA anchors to transfer antibody measurements from 284 reference strips to 512 test strips.

The score measures the orientation of spatial co-abundance across boundaries in one section. Antibody products alone cannot establish cell contact, receptor activation or cell–cell communication.

Run `llm2bio verify t36` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[Seurat](https://doi.org/10.1016/j.cell.2019.05.031) · Local anchor transfer

Seurat used antibody measurements from reference strips. The generalist model received RNA maps, pooled RNA values and aligned histology. A separate RNA-based CellChat analysis scored 0.6289.

[Score evidence](../../../src/llm2bio/data/evidence/t36-model.json) · [Reference data](https://www.10xgenomics.com/datasets/gene-protein-expression-library-of-human-tonsil-cytassist-ffpe-2-standard) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=38)
