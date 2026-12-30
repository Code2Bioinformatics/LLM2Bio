// Qualitative plates, keyboard navigation and the five measured sampling days.
(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const benchmarks = window.L2B_RESULTS;
  const followups = window.L2B_FOLLOWUPS;
  const data = window.L2B_INPUTS;
  const base = "assets/gallery/";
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
  const topics = new Map(data.map(r => [r.id, r.topic]));
  const plates = [
    ["Section time ordering","ARTISTA · Axolotl forebrain",
      "Three measured sections from days 2, 10 and 20 appear from top to bottom. Each point marks a cell. Warm, blue and green light encode neighborhood expression of injury, progenitor and neuronal marker groups. The selected ordering input uses cell density alone.",
      "The model recovered the five sampling days in all three shuffles. Sorting the same sections by cell count gave the same order."],
    ["Single-cell time ordering","Cuomo · Human endoderm",
      "Each ridge shows the original paper’s progress scores for 96 cells collected on that day. Small ticks mark observed scores and the dot marks the median. Each curve is scaled to its own peak.",
      "Scores overlap on the later days. Collection day sets the reference order, and each ridge shows the range of predicted states within a day."],
    ["Section registration","DLPFC · Human cortex",
      "Two sections carry the same PCP4 marker, rendered in cyan and coral. At left they retain their starting positions. At right the model has rotated, translated and rescaled one section. Pale areas show overlap.",
      "The two pairs with wider gaps accounted for most of the difference from grid search. The score measures layer agreement after registration."],
    ["Cortical segmentation","DLPFC · Human cortex",
      "The model drew seven regions on this section. Its outlines and assignments appear at left. The two maps at right show the spatial expression of MBP above PCP4.",
      "The model received the layer names and region count, then drew the boundaries on the section."],
    ["Histology matching","Visium · Breast tissue",
      "A thread follows the rank of the correct expression profile for one histology window. The same four candidates were described using top genes on the left and modules on the right.",
      "Module summaries moved more correct profiles into first place. Some questions share candidates from the same slide."],
    ["Cell-type annotation","Xin · Human islets",
      "Each wheel represents a reference class. Every sector is one cell. Inner rings show marker summaries for alpha, beta, delta and PP cells. The outer ring shows the model’s prediction.",
      "The highlighted alpha cell was called PP. The nearest-centroid control made the same error."],
    ["Cell-cycle phase","FUCCI · Human stem cells",
      "In the original study, lines connect the fluorescence-based phase on the outer ring to the model’s RNA estimate on the inside. Color follows the measured phase. Phase advances clockwise and wraps around at the top.",
      "A supervised circular regression tracked the measured cycle more closely on these cells."],
    ["Lymphoid structures","Visium · Breast tissue",
      "Blue shows measured library depth. Mint marks pathology-labeled tertiary lymphoid structures, coral marks other aggregates and white rims locate the scored centers. The four sections are displayed at independent scales.",
      "Joint image and RNA input helped in some sections. Pathology annotations by van der Leij and Swarbrick, adapted under CC BY 4.0."],
    ["Clone fate bias","LARRY · Mouse blood development",
      "In this earlier experiment, ribbons connect an estimate from one early cell to the monocyte fraction among later monocytes and neutrophils in its clone. Each interval spans 20 percentage points. The width counts clones and color follows the observed fraction.",
      "A shared barcode links each early cell to its later relatives. Each ribbon summarizes the outcome of a group of clones."],
    ["RNA velocity","Mouse pancreas · 3,696 cells",
      "Each dot is a cell, colored by cell type or developmental stage. The box marks the region enlarged at right. White curves trace the local average of RNA velocity directions predicted for 145 pre-endocrine cells.",
      "We scored the eight-gene predictions before projecting them onto the UMAP. Arrowheads show the direction of expression change. Curve lengths reflect the plotting scale."],
    ["Spatially variable genes","DLPFC · Human cortex",
      "Each column pairs genes with similar abundance and detection. Brighter colors indicate stronger smoothed expression. The model saw the maps without gene names.",
      "The model predicted which gene would show a stronger layer pattern in other donors. The two validation donors agreed on 39 of 64 pairs."],
    ["Time-variable genes","Cuomo · Human endoderm",
      "Each column follows one gene over four days. Discovery and validation cohorts use the same 96 columns, ordered by discovery peak day. Color shows the daily donor-level mean standardized within each cohort and gene.",
      "The model received four-day curves and numerical summaries from the discovery cells. The validation cohort supplied the reference ranking."],
    ["RNA localization","Bento · Subcellular imaging",
      "Each panel shows measured RNA molecules for one gene relative to a cell outline and its blue nucleus. Compare the edge-associated CBL pattern with the nuclear enrichment of MALAT1.",
      "Several localization patterns can coexist in one cell. We scored five labels independently across 380 distinct cell–gene views."],
    ["Spot layer assignment","DLPFC · Human cortex",
      "Seven expression modules color the section. The two enlargements show a spot and its six neighbors. The upper call changed from correct to incorrect when the map was added. The lower call was corrected.",
      "The whole-section view helped on seven of eight sections. It also provided expression information beyond the local neighborhood."],
    ["Section neighbors","DLPFC · Human cortex",
      "Four measured sections from one donor appear in recorded order. The two close pairs are grouped together. Color combines MBP, CUX2 and PCP4 expression. The gaps are schematic.",
      "The model identified both pairs for each of two donors and recovered the full sequence for one donor."],
    ["Segmentation quality","DLPFC · Human cortex",
      "Two synthetic partitions of the same tissue are compared against white reference contours. Coral marks disagreement with the annotated layers. The closer fit is on the left.",
      "The experiment tests sensitivity to controlled errors. The smoothest option was more accurate in exactly half the cases."],
    ["Expression from histology","Visium · Breast tissue",
      "The upper heatmap shows measured expression. The lower one shows model estimates from histology. Each section has 16 windows in matching order. Violet indicates lower expression and mint indicates higher expression.",
      "We standardized each gene within each section. Colors show relative expression across windows."],
    ["3D brain reconstruction","Allen CCFv3 · Mouse brain",
      "A point rendering of the model reconstruction. The translucent outer shell surrounds five internal regions. The reader supplied masks for 112 missing planes from 17 ordered anchors.",
      "Order and spacing were known. The interactive lab lets you compare the model, atlas and geometric interpolation on each plane."],
    ["Spatial dynamics","ARTISTA · Axolotl forebrain",
      "This measured day 10 section was hidden from the reader. Color blends local injury, progenitor and neuronal marker expression. Open the two-endpoint comparison below the movie to compare the estimates with the measured maps.",
      "The reader saw days 2 and 20. The reference sequence ranked fourth among six possible assignments of the intermediate predictions."],
    ["Serial section ordering","MERFISH · Mouse brain",
      "Nine measured sections from the first mouse appear in anatomical order. Color encodes local cell density from blue to warm yellow. The maps show mainly one hemisphere and are fitted separately for viewing.",
      "Global order was close even when local neighbors changed. This experiment is independent of the known-order reconstruction."],
    ["Gene super-resolution","osmFISH · Mouse cortex",
      "The overview colors each position by its strongest scaled signal among four genes. The outlined region contains 15 tested bins. The paper’s enlargements compare measured counts and predicted allocations at 60 locations.",
      "The model knew the four-cell totals and cell positions. This evaluates how well it assigns counts within a bin."],
    ["Masked gene detection","osmFISH · Mouse cortex",
      "The same section appears four times. In the paper, larger, brighter points denote higher predicted detection probabilities at the 868 test locations. Dim points show the rest of the tissue.",
      "The model estimated the probability of detecting each hidden gene from the visible genes. The assay recorded whether it detected a molecule."],
    ["Cell mixture fractions","Purified PBMC · Human blood",
      "Every circle is one of 120 mixtures of real cell profiles. The outer ring records known source proportions and the inner disk shows the model estimate. Mismatched arcs reveal allocation errors.",
      "These pools were constructed from four purified libraries. The source of a cell and its type are linked in this design."]
  ];
  plates.push(...followups.map(row => row.plate));
  if (plates.length !== data.length) throw new Error("Missing illustration");
  const highlight = ["t04","t13","t21","t07","t14","t20","t25","t30"];
  const order = data.map((r,i) => i);
  const filters = ["All 38","Highlights","Follow-ups","Space and time","Cell states and fates","Tissue structure","Gene expression","Linked assays"];
  const [all, featured, recent] = filters;
  let active = order;
  const overlay = $("viewer"), board = $("board");
  const pool = data.map((row,i) => {
    const card = make("button", "", "plate-card");
    const art = make("div","","plate-art");
    const code = row.id.toUpperCase();
    const pic = make("img");
    pic.loading = "lazy";
    card.dataset.task = row.id;
    pic.decoding = "async"; pic.width = 1440; pic.height = 960;
    pic.alt = plates[i][1] + ". " + plates[i][0]; pic.dataset.file = base + row.studyId + ".webp" + (["t10","t36"].includes(row.id) ? "?v=flow36" : "");
    const lens = make("span", "↗", "pop");
    art.append(pic,lens);
    const bottom = make("div","","card-name");
    bottom.append(make("span",code,"plate-id"),make("strong",plates[i][0]));
    card.style.setProperty("--cat",colors[row.topic]);
    card.setAttribute("aria-label","Open " + code + ", " + plates[i][0]);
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
      : name === recent ? i >= benchmarks.length : topics.get(data[i].id) === name);
    for (const btn of $("lens").children) btn.setAttribute("aria-pressed",btn.dataset.filter === name);
    $("plates").replaceChildren(...active.map(i => pool[i]));
    $("gallery-count").textContent = active.length + " illustrations and input examples";
    for (const i of active) {
      const pic = pool[i].querySelector("img");
      if (!pic.getAttribute("src")) pic.src = pic.dataset.file;
    }
    $("show-all").firstChild.textContent = name === all ? "View highlights " : "View all 38 tasks ";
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
  // First task page in the manuscript. The RNA velocity gallery uses the E67 atlas.
  const paperSections = ["S8","S16","S31","S27","S37","S12","S14","S38","S21","E67","S34","S20","S40","S28","S11","S33","S36","S42","S46","S9","S50","S52","S53","S54","S55","S56","S57","S58","S23","S39","S59","S15","S19","E61","E51","E52","E53","E55"];
  let current = 0;
  function openPlate(i) {
    current = i;
    const row=data[current], [name,src,caption,note]=plates[current];
    const extra = i >= benchmarks.length;
    const position = active.indexOf(i);
    overlay.dataset.code = row.id;
    overlay.dataset.count = active.length;
    $("folio").textContent=row.id.toUpperCase()+"   /   "+src;
    $("view-name").textContent=name;
    $("view-caption").textContent=extra ? note : caption;
    $("view-result").textContent=extra ? caption : note;
    $("view-data").href=row.source;
    $("view-img").src=pool[i].querySelector("img").dataset.file;
    $("view-img").alt=caption;
    $("view-input").href="#input-"+row.id;
    $("view-study").href="#"+row.id;
    const section = paperSections[i], paper = $("view-paper");
    paper.hidden = !section;
    if (section) {
      const page = (section.startsWith("E") ? 76 : 15) + Number(section.slice(1));
      paper.href = $("manuscript-link").href + "#page=" + page;
      paper.textContent = "Paper · " + section + " ↗";
    }
    $("view-study").onclick=()=>{ overlay.close(); reveal(); };
    $("current-view").textContent=String(position+1).padStart(2,"0")+"  /  "+active.length;
    if (!overlay.open) overlay.showModal();
  }
  function stepPlate(delta) {
    const n=active.length;
    openPlate(active[(active.indexOf(current)+delta+n)%n]);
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
      $("poster-pic").src="assets/LLM2Bio-38-tasks.png?v=flow36";board.showModal();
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
    img.src=base+"day-"+t+".webp";$("tissues").append(img);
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
      $("marker-image").src=base+"osm-"+(g==="Combined"?"targets":g)+".webp";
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
  const resultLinks = new Set(data.flatMap(row => ["#" + row.id, "#" + row.studyId]));
  function linkTarget(){
    const h=location.hash.toLowerCase();
    if (resultLinks.has(h)) reveal();
    if(h==="#all-tasks") choose(all,true);
    if(h==="#follow-ups") choose(recent,true);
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
    if(link && resultLinks.has(link.hash.toLowerCase())) reveal();
  });
  overlay.addEventListener("close", () => {
    if (location.hash.startsWith("#gallery-t")) history.replaceState(null, "", "#gallery");
  });
  window.addEventListener("hashchange",linkTarget);
  linkTarget();
})();
