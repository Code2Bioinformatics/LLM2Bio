// Gallery illustrations. The selected inputs are stored separately.
window.L2B_FOLLOWUPS = [
  {
    "id": "t24",
    "source": "https://www.10xgenomics.com/datasets/5-k-peripheral-blood-mononuclear-cells-pbm-cs-from-a-healthy-donor-with-cell-surface-proteins-next-gem-3-1-standard-3-1-0",
    "plate": [
      "Surface proteins from RNA",
      "CITE-seq · Human blood",
      "In this earlier experiment, each filled dot represents one of 96 blood cells. Lines connect measured antibody profiles to model estimates, shown as rings. Blue, green, purple and orange mark T-like, myeloid-like, NK-like and B-like RNA profiles.",
      "How well do RNA profiles predict eight surface protein signals?"
    ]
  },
  {
    "id": "t25",
    "source": "https://www.10xgenomics.com/datasets/5-k-peripheral-blood-mononuclear-cells-pbm-cs-from-a-healthy-donor-with-cell-surface-proteins-next-gem-3-1-standard-3-1-0",
    "plate": [
      "RNA–protein matching",
      "CITE-seq · Human blood",
      "Lines pair RNA profiles on the left with antibody profiles on the right. Larger teal dots show higher RNA levels. Antibody scores run from purple to red. Teal links mark correct matches and orange links mark errors.",
      "Which antibody profile belongs to the same cell as each RNA profile?"
    ]
  },
  {
    "id": "t26",
    "source": "https://www.10xgenomics.com/datasets/pbmc-from-a-healthy-donor-no-cell-sorting-3-k-1-standard-2-0-0",
    "plate": [
      "RNA from open chromatin",
      "Multiome · Human blood",
      "Each pair of tracks shows the same gene in two donors. Blue bars mark open chromatin near the transcription start site and teal bars mark peaks in the flanking regions. The eight genes share one distance scale.",
      "Can chromatin accessibility predict the relative abundance of RNA?"
    ]
  },
  {
    "id": "t27",
    "source": "https://doi.org/10.1038/nbt.4042",
    "plate": [
      "Blood cell responses",
      "Kang et al. · Human blood",
      "Each dot compares a measured change in expression on the horizontal axis with a model estimate on the vertical axis. Orange marks CD4 T cells and blue marks CD14-positive monocytes. The dashed line marks exact agreement.",
      "How do expression changes differ between two blood cell types?"
    ]
  },
  {
    "id": "t28",
    "source": "https://doi.org/10.52202/079017-0650",
    "plate": [
      "Expression signatures",
      "Open Problems · Human blood",
      "In this companion experiment, the left grid shows measurements in a fourth cell context and the right grid shows estimates. Blue marks negative scores. Warm colors mark positive scores. Larger dots indicate stronger changes.",
      "Which expression signatures match across different cell types?"
    ]
  },
  {
    "id": "t29",
    "source": "https://doi.org/10.1126/science.aaw3381",
    "plate": [
      "Clonal RNA prediction",
      "LARRY · Mouse blood development",
      "In this earlier experiment, each line connects measured day 6 Ngp expression in one clone (cyan) with the estimate from day 2 cells (orange). The 96 clones are sorted by the estimate. Small cyan dots mark zero expression.",
      "What will relatives of the day 2 cells express on day 6?"
    ]
  },
  {
    "id": "t30",
    "source": "https://www.10xgenomics.com/datasets/visium-cytassist-gene-and-protein-expression-library-of-human-tonsil-with-add-on-antibodies-h-e-6-5-mm-ffpe-2-standard",
    "plate": [
      "Tonsil protein mapping",
      "Visium · Human tonsil",
      "The 96 tissue blocks on the left retain their positions in a human tonsil section. Dots on the right show measured CD3E abundance ranked within each group of 12 blocks. Colors run from slate blue at the low end through teal to violet at the high end.",
      "Can RNA and histology reveal where protein signals peak in a tonsil?"
    ]
  },
  {
    "id": "t31",
    "source": "https://doi.org/10.5281/zenodo.20186357",
    "plate": [
      "Cell division forecasting",
      "LFCT · U87 microscopy",
      "Two targets from the same field appear at three times before the cutoff. The wide views show observed motion and neighboring cell positions. The score uses only future branches from the curated lineage record.",
      "Which of two cell tracks will branch in the next hour?"
    ]
  },
  {
    "id": "t32",
    "source": "https://doi.org/10.5281/zenodo.14774038",
    "plate": [
      "Cell cycle from images",
      "Leger et al. · RPE1 microscopy",
      "Each row follows one RPE1 cell over two hours. Frames are one hour apart. The same intensity scale maps weaker H2B fluorescence to light teal and stronger fluorescence to deep blue.",
      "What fraction of a cell’s cycle has elapsed at the last visible frame?"
    ]
  },
  {
    "id": "t33",
    "source": "https://doi.org/10.1038/s41586-022-05046-9",
    "plate": [
      "Live-seq pair ordering",
      "Live-seq · Mouse cells",
      "Each group represents one gene. Lines connect earlier RNA readings in blue to day 2 readings in orange. Pink follows one pair across all four genes. The display uses nine pair IDs. The original study confirmed eight pairs by barcode.",
      "Which of two paired RNA records was collected later?"
    ]
  },
  {
    "id": "t34",
    "source": "https://github.com/aristoteleo/spateo-viewer/tree/4b9552b7f1e67df5532104ab538a2a6a553ff83c/stviewer/assets/dataset",
    "plate": [
      "Regional RNA change",
      "Drosophila · Early embryo",
      "Each dot represents an early observation. The upper map shows spliced lola RNA and the lower map shows unspliced lola RNA. The model predicts change across tissue bands in a different embryo.",
      "How will spliced RNA levels change in each tissue band at the next stage?"
    ]
  },
  {
    "id": "t35",
    "source": "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE135382",
    "plate": [
      "Double-positive events",
      "PIC-seq · Mouse lymph node",
      "Each row shows one of twelve sorting events. Circle size encodes observed marker counts. Mint and coral distinguish the two marker groups. The model received these values in a numerical table.",
      "Which measured events came from the double-positive sorting gate?"
    ]
  },
  {
    "id": "t36",
    "source": "https://www.10xgenomics.com/datasets/visium-cytassist-gene-and-protein-expression-library-of-human-tonsil-with-add-on-antibodies-h-e-6-5-mm-ffpe-2-standard",
    "plate": [
      "PD-L1 and PD-1 across tissue",
      "Visium · Human tonsil",
      "The left circle shows LLM predictions and the right shows measured protein patterns. Each arc groups tissue strips by RNA markers. Wider ribbons count more boundaries, pointing from the PD-L1 side to the PD-1 side of the stronger product.",
      "The rings show 72 boundaries between different RNA profiles. The full test includes 56 more within profiles. The model matched 100 of 128 protein orientations. These patterns alone cannot establish cell signaling."
    ]
  },
  {
    "id": "t37",
    "source": "https://doi.org/10.5281/zenodo.8143826",
    "plate": [
      "Fluorescence forecasting",
      "MCF7 · Live imaging",
      "Each pair of traces follows Cdt1 in mint and Geminin in coral over four hourly observations for one cell. The display compresses the intensity range. The input table preserves the original values.",
      "What will two fluorescence reporters read one and two hours later?"
    ]
  },
  {
    "id": "t39",
    "source": "https://doi.org/10.5281/zenodo.17246900",
    "plate": [
      "Spatial ion direction",
      "MALDI · Mouse brain",
      "Each row represents one directed pair of neighboring blocks. Color and length encode the sign and size of RNA panel changes, with increases in mint and decreases in violet. The model received the numbers in a table.",
      "Which mass peaks rise or fall between neighboring brain regions?"
    ]
  }
];
