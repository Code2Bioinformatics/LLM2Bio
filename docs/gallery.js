// Qualitative plates, keyboard navigation and the five measured sampling days.
(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const data = window.L2B_INPUTS;
  const base = "assets/gallery/";
  const asset = (path, version = "") => typeof l2bAsset === "function" ? l2bAsset(path) : path + version;
  const make = (tag, text, className) => {
    const el = document.createElement(tag);
    if (text) el.textContent = text;
    if (className) el.className = className;
    return el;
  };
  const colors = {
    "Space and time":"#76d2ff", "Cell states and fates":"#86eddb", "Tissue structure":"#bfacff",
    "Gene expression":"#ffb691", "Linked assays":"#f5aaca"
  };
  // Key the illustration to the task so reordering the catalog cannot change the caption.
  const plates = {
    "t01": ["Section time ordering", "ARTISTA · Axolotl forebrain",
      "Three sections show the injury response on days 2, 10 and 20, from top to bottom. Warm, blue and green tones mark local expression of injury, progenitor and neuronal genes.",
      "The model saw cell-density maps without gene labels. Both the model and a control that sorted sections by cell count recovered the order of all five sections in three shuffles."],
    "t02": ["Single-cell time ordering", "Cuomo · Human endoderm",
      "Each ridge shows progress estimates for 96 cells collected on one day. Ticks represent individual cells and dots mark medians. Cells sampled on consecutive days can occupy overlapping states.",
      "These ridges illustrate estimates from expression profiles. The linked experiment adds daily reference profiles from separate donors and measures agreement with sampling day."],
    "t03": ["Section registration", "DLPFC · Human cortex",
      "Cyan and coral show PCP4 expression on neighboring sections. Pale areas mark overlap. At right, one section has moved according to the model’s rotation, scale and translation.",
      "Four gene maps per section supplied landmarks. We measured how often cortical layers agreed across six section pairs."],
    "t04": ["Cortical segmentation", "DLPFC · Human cortex",
      "The model traced seven regions on the section at left. The two maps on the right show MBP expression above PCP4 expression.",
      "Given the layer names and region count, the model used expression maps to locate the boundaries."],
    "t05": ["Histology matching", "Visium · Breast tissue",
      "Follow each line to see the rank of the correct RNA profile for one tissue image. The four candidates stayed the same. The left view lists abundant genes and the right groups genes by function.",
      "The model placed more correct profiles first with grouped signals. It compared each image with RNA measured on the same slide."],
    "t06": ["Cell-type annotation", "Xin · Human islets",
      "Each wheel represents a known cell type and each sector a cell. Inner rings summarize marker expression. The outer ring shows the model’s prediction. The highlighted alpha cell was called PP.",
      "With four hormone genes hidden, the model identified 53 of 96 cells from their 20 most abundant transcripts and 95 from a 32-marker panel."],
    "t07": ["Cell-cycle phase", "FUCCI · Human iPSCs",
      "Lines connect each cell’s fluorescence phase on the outer ring to its RNA-based estimate on the inner ring. Color follows the measured phase. The cycle runs clockwise.",
      "Fluorescence provides an independent measure of phase. The input example shows how 13 RNA features and eight reference profiles place a cell on the cycle."],
    "t08": ["Lymphoid structures", "Visium · Breast tissue",
      "Blue shows sequencing depth. Mint marks tertiary lymphoid structures, coral marks other aggregates and white circles mark the sites evaluated. Each section has its own scale.",
      "The model used histology and RNA from three neighborhood sizes. Pathology annotations by van der Leij and Swarbrick, adapted under CC BY 4.0."],
    "t09": ["Clone fate bias", "LARRY · Mouse blood development",
      "Ribbons connect estimates from one cell per clone on day 2 to the measured monocyte fraction among monocytes and neutrophils on days 4 and 6. Width shows the number of clones in each 20-point band.",
      "The input example summarizes all sampled undifferentiated cells in each clone on day 2. A shared barcode links the cells across sampling days."],
    "t10": ["RNA velocity direction", "Mouse pancreas · 3,696 cells",
      "Each dot is a cell, colored by cell type or developmental stage. White curves show the local average of predicted RNA changes for 145 pre-endocrine cells. The right view enlarges the boxed region.",
      "We scored direction against an eight-gene proxy before projection onto the map. Arrow length sets the display scale."],
    "t11": ["Spatially variable genes", "DLPFC · Human cortex",
      "Each column pairs genes with similar abundance and detection. Brighter colors indicate stronger local expression. The model saw anonymous candidate genes alongside six anatomical markers.",
      "Which gene varies more across cortical layers in other donors? The model and Moran’s I each matched the reference in 49 of 64 pairs."],
    "t12": ["Temporally variable genes", "Cuomo · Human endoderm",
      "Each column follows one gene across four days. The two cohorts share the same 96 columns, ordered by the day of peak expression in the discovery cohort. Color shows standardized daily expression.",
      "The model ranked time effects using four-day curves and a numerical table. A separate set of donors supplied the reference ranking."],
    "t13": ["RNA localization", "Bento · Subcellular imaging",
      "Each panel shows molecules of one gene inside a cell outline with its nucleus in blue. Compare the edge-associated pattern of CBL with the nuclear concentration of MALAT1.",
      "One gene can occupy several compartments. We scored five labels independently across 380 cell–gene pairs."],
    "t14": ["Spot layer assignment", "DLPFC · Human cortex",
      "Colors show seven gene expression modules. Each close-up shows one spot and six neighbors. With the whole-section map, the model misclassified the upper spot and corrected its prediction for the lower spot.",
      "The model assigned 129 of 192 spots correctly from the local table and 156 with the map. We used the expert labels only for scoring."],
    "t15": ["Section neighbors", "DLPFC · Human cortex",
      "Four sections from one donor appear in anatomical order. The larger gap separates two adjacent pairs. Color combines MBP, CUX2 and PCP4 expression. The spacing is schematic.",
      "From anonymous marker maps, the model recovered both neighboring pairs for each of two donors and the full sequence for one."],
    "t16": ["Segmentation quality", "DLPFC · Human cortex",
      "White contours show the reference layers. Coral marks disagreement with two synthetic partitions of the same tissue. The closer fit appears on the left.",
      "The model saw expression and two candidate maps. We hid the reference outlines and tested whether the model could identify the closer fit."],
    "t17": ["Expression from histology", "Visium · Breast tissue",
      "The upper heatmap shows measured gene expression. The lower one shows estimates from stained tissue images. Each section has 16 windows in the same order. Violet indicates lower expression and mint higher expression.",
      "We compared relative expression across windows within each section. The model received histology and the names of eight genes."],
    "t18": ["3D brain reconstruction", "Allen CCFv3 · Mouse brain",
      "The translucent shell encloses five internal regions. The model filled 112 missing planes from 17 anchors at known positions in an ordered stack.",
      "The score measures overlap within the five regions. Explore individual planes in the 3D viewer to compare the reconstruction with the atlas and geometric interpolation."],
    "t19": ["Spatial dynamics", "ARTISTA · Axolotl forebrain",
      "This measured day 10 section was hidden during prediction. Color combines local expression of injury, progenitor and neuronal markers.",
      "From days 2 and 20, the model estimated maps for days 5, 10 and 15. The separate animation illustrates motion inferred from all five sections."],
    "t20": ["Serial section ordering", "MERFISH · Mouse brain",
      "Nine sections from one mouse appear in anatomical order. Blue to warm yellow encodes increasing local cell density. The model saw shuffled density maps for each of two brains.",
      "The model ordered 10,678 of 10,731 pairs correctly in the first shuffle of 147 sections. The other mouse contributed 66 sections. Mean Kendall’s τ was 0.9903 across two shuffles per mouse."],
    "t21": ["Expression super-resolution", "osmFISH · Mouse cortex",
      "Each position takes the color of its strongest scaled signal among four genes. The outlined region spans 15 bins. Enlargements show measurements and estimates for 60 cells in the eight-guide example.",
      "The linked input combines 29 guide genes with 302 reference cells. Each prediction divides a known gene count among four cells."],
    "t22": ["Masked gene detection", "osmFISH · Mouse cortex",
      "Each view shows one of four masked genes in the same section. Brighter, larger points mark higher detection probabilities in the eight-guide example. Dim points give the surrounding tissue context.",
      "The linked input uses 29 guide genes and 302 reference cells. The target is RNA detection at each of 868 locations, with bin totals hidden."],
    "t23": ["Cell mixture proportions", "Zheng PBMCs · Human blood",
      "Each circle represents a pool of cells from four purified populations. The outer ring records source proportions and the inner disk shows the model estimate. Mismatched arcs reveal errors.",
      "The model received pooled marker counts, pool size and average profiles for the four sources. We tested 120 constructed mixtures."],
    "t24": ["Surface proteins from RNA", "10x CITE-seq · Human blood",
      "Each dot marks a measured antibody profile for one of 96 cells. Lines connect the dots to model estimates shown as rings. Colors identify broad RNA profiles.",
      "This view illustrates prediction with reference profiles. The linked input adds paired RNA and protein distributions from 4,158 cells in another library."],
    "t25": ["RNA–protein matching", "10x CITE-seq · Human blood",
      "Lines pair RNA profiles on the left with antibody measurements on the right. Larger teal dots show more RNA. Antibody values run from purple to red. Teal links mark correct matches and orange links mark errors.",
      "Each group held four cells with shuffled antibody profiles. The model and ridge matching each recovered 74 of 96 pairings."],
    "t26": ["RNA from open chromatin", "10x Multiome · Human blood",
      "Each pair of tracks shows the same gene in two donors. Blue bars mark accessible chromatin near the transcription start site. Teal bars mark flanking peaks. The eight genes share a distance scale.",
      "The model used promoter and flanking accessibility to estimate relative RNA abundance across groups of nuclei."],
    "t27": ["Blood cell responses", "Kang et al. · Human blood",
      "Each point compares a measured expression change on the horizontal axis with the model estimate on the vertical axis. Orange marks CD4 T cells and blue marks CD14-positive monocytes. The dashed line marks agreement.",
      "The model saw the starting level and four paired references for each anonymous feature. It estimated the missing change in expression."],
    "t28": ["Expression signature matching", "Open Problems · Human blood",
      "The left grid shows measurements in a fourth cell population and the right shows estimates. Blue marks negative values and warm colors mark positive values. Larger dots indicate stronger changes.",
      "The model matched 65 of 80 profiles with tables and 70 with tables plus plots. Instructions and group counts per session also differed. With identical instructions and shuffled order, both formats yielded 68 of 80."],
    "t29": ["Clonal RNA prediction", "LARRY · Mouse blood development",
      "Lines connect measured day 6 Ngp expression in each clone (cyan) with estimates from day 2 cells (orange). The 96 clones are sorted by the estimate. Small cyan dots mark zero expression.",
      "This view illustrates one gene. The model predicted mean day 6 expression for eight genes per clone using day 2 profiles and a reference set of clones."],
    "t30": ["Tonsil protein mapping", "Visium · Human tonsil",
      "The 96 blocks at left retain their positions within one tissue section. Dots at right show measured CD3E abundance ranked within groups of 12. Colors range from slate blue at the low end to violet at the high end.",
      "The model paired RNA maps with histology to rank blocks by CD20, CD3E and CD11c abundance."],
    "t31": ["Cell division forecasting", "LFCT · U87 microscopy",
      "Two cells in the same field appear at three times before the cutoff. Wider views show their motion and nearby cells. The lineage record reveals which track branched over the next hour.",
      "In the microscopy ablation, the model identified the dividing cell in 31 of 60 pairs from motion and neighborhood data and in 51 with images. Both inputs used the same layout and reversed A/B labels."],
    "t32": ["Cell cycle from microscopy", "RPE1 · Leger et al. · Microscopy",
      "Each row follows one cell for two hours. The three frames are one hour apart. Light teal to deep blue encodes increasing nuclear H2B fluorescence.",
      "The model estimated the fraction of time between two divisions. The linked input also includes radial summaries from 25 frames spanning the same interval."],
    "t33": ["Live-seq pair ordering", "Live-seq · Mouse cells",
      "Each group represents one gene. Lines connect early RNA readings in blue to day 2 readings in orange. Pink follows one pair across all four genes.",
      "The model identified the day 2 sample for all nine anonymized pair IDs. The source paper documents eight barcode-confirmed pairs. Their correspondence to the nine IDs is unresolved."],
    "t34": ["Regional RNA change", "Drosophila · Early embryo",
      "Each dot represents one early observation. The upper map shows spliced lola RNA and the lower map shows unspliced lola RNA.",
      "The model estimated changes in ten genes across tissue bands. Measurements at the next developmental stage came from a different embryo."],
    "t35": ["Double-positive sort events", "PIC-seq · Mouse lymph node",
      "The twelve rows correspond to sorting events. Circle size encodes observed marker counts. Mint and coral distinguish the two marker groups.",
      "Given the counts and three gate averages, the model estimated the probability that each event came from the double-positive sorting gate."],
    "t36": ["PD-L1 and PD-1 orientation", "Visium · Human tonsil",
      "Predictions appear at left and protein measurements at right. Ribbons run from the PD-L1 side to the PD-1 side of the stronger cross-boundary product. Width counts boundaries between distinct RNA profiles.",
      "The rings show 72 boundaries between profiles. With 56 more within profiles, the model matched 100 of 128 orientations of spatial protein co-abundance."],
    "t37": ["Fluorescence forecasting", "MCF7 · Live imaging",
      "Each pair of traces follows Cdt1 in mint and Geminin in coral in one cell. The plot uses a logarithmic scale. The table gives the measured intensities.",
      "From four hourly readings, the model forecast each reporter one and two hours ahead. The evaluation uses 32 complete cell tracks."],
    "t38": ["Spatial ion direction", "MALDI · Mouse brain",
      "Each row links two neighboring brain regions. Bar length shows the size of the change in RNA signal between them. Mint marks an increase and violet a decrease.",
      "Given RNA differences and 73 paired examples, the model predicted whether each of three ion peaks rose or fell across 61 pairs of regions. The score averages two readings of the same pairs."]
  };
  if (Object.keys(plates).length !== data.length || data.some(row => !plates[row.id])) {
    throw new Error("Each task requires a gallery illustration");
  }
  const highlight = ["t04","t13","t21","t07","t14","t20","t25","t30"];
  const order = data.map((r,i) => i);
  const all = "All " + data.length, featured = "Highlights";
  const filters = [all, featured, ...Object.keys(colors)];
  let active = order;
  const overlay = $("viewer"), board = $("board");
  const pool = data.map((row,i) => {
    const card = make("button", "", "plate-card");
    const art = make("div","","plate-art");
    const code = row.id.toUpperCase();
    const [title, source] = plates[row.id];
    const pic = make("img");
    pic.loading = "lazy";
    card.dataset.task = row.id;
    pic.decoding = "async"; pic.width = 1440; pic.height = 960;
    pic.alt = source + ". " + title;
    pic.dataset.file = asset(base + row.id + ".webp", ["t10","t36"].includes(row.id) ? "?v=flow36" : "");
    const lens = make("span", "↗", "pop");
    art.append(pic,lens);
    const bottom = make("div","","card-name");
    bottom.append(make("span",code,"plate-id"),make("strong",title));
    card.style.setProperty("--cat",colors[row.topic]);
    card.setAttribute("aria-label","Open " + code + ", " + title);
    card.append(art,bottom);
    card.onclick = () => openPlate(i);
    const tile = make("div", "", "input-tile");
    const link = make("a", row.mode + " input", "input-shortcut");
    link.href = "#input-" + row.id;
    link.setAttribute("aria-haspopup","dialog");
    link.setAttribute("aria-label", "View " + code + " model input, " + row.mode);
    link.append(make("span","↗"));
    tile.append(card,link);
    return tile;
  });
  function choose(name, focus = false) {
    active = name === all ? order : order.filter(i => name === featured ? highlight.includes(data[i].id)
      : data[i].topic === name);
    for (const btn of $("lens").children) btn.setAttribute("aria-pressed",btn.dataset.filter === name);
    $("plates").replaceChildren(...active.map(i => pool[i]));
    $("gallery-count").textContent = active.length + " illustrations and input examples";
    for (const i of active) {
      const pic = pool[i].querySelector("img");
      if (!pic.getAttribute("src")) pic.src = pic.dataset.file;
    }
    $("show-all").firstChild.textContent = name === all ? "View highlights " : "View all " + data.length + " tasks ";
    $("show-all").onclick = () => choose(name === all ? featured : all, true);
    if (focus) {
      $("gallery").scrollIntoView();
      $("lens").querySelector('[aria-pressed="true"]').focus({preventScroll:true});
    }
  }
  for (const filter of filters) {
    const button=make("button",filter);
    button.dataset.filter=filter;
    button.onclick=() => choose(filter);
    $("lens").append(button);
  }
  choose(all);
  const paper = $("view-paper");
  paper.href = $("manuscript-link").href;
  paper.textContent = "Preprint ↗";
  paper.hidden = false;
  let current = 0;
  function openPlate(i) {
    current = i;
    const row=data[current], [name,src,caption,note]=plates[row.id];
    const position = active.indexOf(i);
    overlay.dataset.code = row.id;
    overlay.dataset.count = active.length;
    $("folio").textContent=row.id.toUpperCase()+"   /   "+src;
    $("view-name").textContent=name;
    $("view-caption").textContent=caption;
    $("view-result").textContent=note;
    $("view-data").href=row.source;
    $("view-img").src=pool[i].querySelector("img").dataset.file;
    $("view-img").alt=caption;
    $("view-input").href="#input-"+row.id;
    $("view-study").href="#"+row.id;
    $("view-study").onclick=()=>{ overlay.close(); reveal(); };
    $("current-view").textContent=String(position+1).padStart(2,"0")+"  /  "+active.length;
    if (!overlay.open) overlay.showModal();
  }
  function stepPlate(delta) {
    const n=active.length;
    openPlate(active[(active.indexOf(current)+delta+n)%n]);
    if (location.hash.toLowerCase().startsWith("#gallery-t")) {
      try { history.replaceState(null, "", "#gallery-" + data[current].id); } catch {}
    }
  }
  $("view-close").onclick=()=>overlay.close();
  $("view-prev").onclick=()=>stepPlate(-1);
  $("view-next").onclick=()=>stepPlate(1);
  overlay.onkeydown=e=>{
    if (e.key==="ArrowLeft" || e.key==="ArrowRight") {
      e.preventDefault();stepPlate(e.key==="ArrowLeft"?-1:1);
    }
  };
  function showBoard() {
    if (!board.open) {
      $("poster-pic").src=asset("assets/LLM2Bio-38-tasks.png","?v=flow36");board.showModal();
    }
  }
  $("open-board").onclick=showBoard;
  $("board-close").onclick=()=>board.close();
  for (const dialog of [board,overlay]) {
    dialog.onclick=e=>{
      if(e.target!==dialog) return;
      const r=dialog.getBoundingClientRect();
      if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom) dialog.close();
    };
  }
  // A pause holds the currently displayed measurement. A new frame does not
  // represent movement or a tracked cell from the preceding section.
  const days=[2,5,10,15,20], annotation=[7668,8106,9436,9663,11316];
  const frames=window.TIMELINE;
  const terms=["Share of cells per bin","ATF3 · TNC · S100A10","SOX2 · NES · SLC1A3","DCX · GAP43 · NPTX1"];
  const palette=["0b1c33","174275","087fa7","4bdcc1","f5df79","ff7955"].map(h=>h.match(/../g).map(c=>parseInt(c,16)));
  function paint(id,grid,peak){
    const ctx=$(id).getContext("2d");
    ctx.clearRect(0,0,512,256);
    grid.forEach((row,y)=>row.forEach((v,x)=>{
      const z=Math.sqrt(Math.max(0,Math.min(1,v/peak)))*5;
      const low=Math.min(4,Math.floor(z)),t=z-low;
      const rgb=palette[low].map((c,k)=>Math.round((1-t)*c+t*palette[low+1][k]));
      ctx.fillStyle="rgb("+rgb.join(",")+")";
      ctx.fillRect(32*x,32*y,30.5,30.5);
    }));
  }
  let day = 2, playing = !matchMedia("(prefers-reduced-motion: reduce)").matches;
  let inView = false, timer;
  const obs=days.map((t,i)=>{
    const img=make("img");img.alt="Day "+t+" tissue";img.width=1080;img.height=880;
    img.src=asset(base+"day-"+t+".webp");$("tissues").append(img);
    const step=make("button","Day "+t);
    step.onclick=()=>{day=i;playing=false;update();};
    $("daystrip").append(step);
    return img;
  });
  function schedule() {
    clearTimeout(timer);
    if(playing && inView && !document.hidden && !overlay.open && !board.open && !$("input-guide").open) {
      timer=setTimeout(()=>{day=(day+1)%5;update();},2550);
    }
  }
  function update(){
    const ch=$("channel").selectedIndex;
    for(const [i,img] of obs.entries()){
      img.classList.toggle("now",i===day);
      $("daystrip").children[i].setAttribute("aria-pressed",String(i===day));
    }
    $("daycount").textContent="Day "+days[day]+"  /  "+annotation[day].toLocaleString("en-US")+" cells";
    $("signal-name").textContent=day===0||day===4?"Given to model":"Model prediction";
    $("channel-label").textContent=terms[ch]+" · Shared square-root scale";
    paint("signal-real",frames.reference[day][ch],frames.peak[ch]);
    paint("signal-est",frames.estimate[day][ch],frames.peak[ch]);
    $("auto").setAttribute("aria-label",playing?"Pause animation":"Play animation");
    $("auto").innerHTML=playing?'<svg viewBox="0 0 24 24"><path d="M8 5v14M16 5v14" stroke-width="3"/></svg>':'<svg viewBox="0 0 24 24"><path d="M6 4l13 8L6 20z" fill="currentColor"/></svg>';
    schedule();
  }
  $("auto").onclick=()=>{playing=!playing;update();};
  $("channel").onchange=update;
  const observer=new IntersectionObserver(entries=>{
    inView=entries[0].isIntersecting;schedule();
  },{threshold:0.15});
  observer.observe($("story"));
  document.addEventListener("visibilitychange",schedule);
  for(const modal of [overlay,board,$("input-guide")]) modal.addEventListener("close",schedule);
  update();
  const genes=["Combined","Gad2","Aldoc","Plp1","Tbr1"];
  for(const g of genes){
    const b=make("button",g);
    b.onclick=()=>{
      for(const k of $("marker-list").children)k.setAttribute("aria-pressed",String(k===b));
      $("marker-image").src=asset(base+"osm-"+(g==="Combined"?"targets":g)+".webp");
      $("marker-image").alt=g+" expression across 4,363 distinct cell positions";
    };
    $("marker-list").append(b);
  }
  $("marker-list").firstChild.click();
  function reveal(){
    $("score-list").hidden=false;$("reveal").setAttribute("aria-expanded","true");
    $("reveal").textContent="Hide scores";
  }
  $("reveal").onclick=()=>{
    if ($("score-list").hidden) reveal();
    else {$("score-list").hidden=true;$("reveal").setAttribute("aria-expanded","false");$("reveal").textContent="View all scores";}
  };
  const resultLinks = new Set(data.map(row => "#" + row.id));
  function linkTarget(){
    const h=window.l2bTaskHash(location.hash);
    if (overlay.open && !h.startsWith("#gallery-t")) overlay.close();
    if (board.open && h !== "#board") board.close();
    if (resultLinks.has(h)) reveal();
    if(h==="#all-tasks") choose(all,true);
    if(h==="#board") showBoard();
    if (h.startsWith("#gallery-t")) {
      const i = data.findIndex(r => h === "#gallery-" + r.id);
      if (i < 0) return;
      if (!active.includes(i)) choose(all);
      pool[i].scrollIntoView({block:"center",behavior:"instant"});
      openPlate(i);
    }
  }
  document.addEventListener("click",e=>{
    const link=e.target.closest('a[href^="#"]');
    if(link && resultLinks.has(window.l2bTaskHash(link.hash))) reveal();
  });
  overlay.addEventListener("close", () => {
    // A close event can arrive after navigation to a different task.
    if (!overlay.open && window.l2bTaskHash(location.hash) === "#gallery-" + overlay.dataset.code) {
      history.replaceState(null, "", "#gallery");
    }
  });
  board.addEventListener("close", () => {
    if (location.hash.toLowerCase() === "#board") history.replaceState(null, "", "#gallery");
  });
  window.addEventListener("hashchange",linkTarget);
  linkTarget();
})();
