// Deep links keep the gallery and the examples independently addressable.
(() => {
  "use strict";
  const rows = window.L2B_INPUTS;
  const samples = window.L2B_EXAMPLES;
  const $ = id => document.getElementById(id);
  const el = key => $("input-" + key);
  const modal = el("guide"), large = el("large");
  const actions = ["preview", "prompt", "response"];
  let position = 0, currentView = "preview", previousHash = "";
  const number = n => n.toLocaleString("en-US");
  const imageURL = (key, i) => {
    const path = "inputs/" + key + "/" + String(i+1).padStart(2, "0") + ".png";
    return typeof l2bAsset === "function" ? l2bAsset(path) : path;
  };
  const cell = (tag, text) => {
    const node = document.createElement(tag);
    node.textContent = text;
    return node;
  };
  for (const [i,r] of rows.entries()) {
    el("choose").add(new Option(r.id.toUpperCase() + "   " + r.title, String(i)));
  }
  function showSheet(i) {
    const row = rows[position], data = row.packet.images[i];
    el("sheets").selectedIndex = i;
    el("image").src = imageURL(row.id, i);
    el("image").alt = row.id.toUpperCase() + " · " + data.label + ". " + row.display;
    el("dimensions").textContent = data.width + " × " + data.height;
  }
  el("sheets").onchange = e => showSheet(e.target.selectedIndex);
  function scale(actual) {
    $("large-scroll").classList.toggle("native", actual);
    $("large-scale").textContent = actual ? "Fit image" : "Actual size";
    $("large-scroll").scrollTo(0,0);
  }
  function zoom() {
    const row = rows[position];
    $("large-image").src = $("large-download").href = el("image").src;
    $("large-image").alt = el("image").alt;
    $("large-caption").textContent = row.id.toUpperCase() + " · " + el("sheets").selectedOptions[0].text;
    $("large-download").download = String(el("sheets").selectedIndex + 1).padStart(2, "0") + ".png";
    scale(false);
    large.showModal();
  }
  el("inspect").onclick = el("zoom").onclick = zoom;
  $("large-close").onclick = () => large.close();
  $("large-image").onclick = $("large-scale").onclick = () => scale(!$("large-scroll").classList.contains("native"));

  function view(key) {
    currentView = key;
    const r = rows[position], ex = samples[r.id];
    const isPreview = key === "preview", isReply = key === "response";
    for (const action of actions) el(action).setAttribute("aria-pressed", String(action === key));
    el("visual").hidden = !isPreview;
    el("text").hidden = isPreview;
    el("text-label").textContent = isReply ? "Recorded prediction · may contain errors" : "English prompt · " + number(r.packet.english_tokens) + " text tokens";
    el("copy").textContent = isReply ? "Copy answer" : "Copy prompt";
    el("raw").textContent = isPreview ? "" : ex[key];
    el("raw").scrollTo(0,0);
    el("status").textContent = "";
  }
  for (const action of actions) el(action).onclick = () => view(action);

  function render(i) {
    position = i;
    const row = rows[i], p = row.packet, n = p.images.length;
    modal.dataset.code = row.id;
    el("choose").selectedIndex = i;
    el("id").textContent = row.id.toUpperCase() + "  /  " + row.mode;
    el("title").textContent = row.question;
    el("sample").textContent = row.sample;
    el("format").textContent = row.model_input;
    el("unit").textContent = row.packet_unit;
    for (const key of ["prepare","display","answer","decode","limit","selection"]) el(key).textContent = row[key];
    el("metric").textContent = row.metric + "  ·  " + row.direction + " is better";
    el("llm").textContent = "LLM " + row.model_display;
    el("control").textContent = row.comparison_name + " " + row.comparison_display;
    el("github").href = "https://github.com/Code2Bioinformatics/LLM2Bio/tree/main/docs/inputs/" + row.id;
    el("study").href = "#" + row.id;
    el("data").href = row.source;
    el("spec").textContent = number(p.english_tokens) + " text tokens  ·  " +
      (n ? n + (n === 1 ? " PNG" : " PNGs") : "Table only") + "  ·  Answer excluded from ZIP";
    el("about").textContent = "This English edition keeps the original measurements and image pixels. Instructions were adapted for reuse. " +
      (p.note || "The response is a historical prediction. Scores cover the full evaluation.");
    el("origin").textContent = "Text lengths use o200k_base. The archived text for this example contains " +
      number(p.historical_text_tokens) + " tokens. Both counts exclude images, chat formatting and any instructions outside these files.";
    modal.querySelector("details").open = false;
    el("sheet").hidden = !n;
    el("table").hidden = !!n;
    if (n) {
      el("sheets").replaceChildren(...p.images.map((image, index) =>
        new Option((index + 1) + " / " + n + "   " + image.label, String(index))));
      el("sheets").disabled = n === 1;
      showSheet(p.preview - 1);
    } else {
      el("image").removeAttribute("src");
      const table = el("table").querySelector("table");
      table.replaceChildren();
      for (const [index, line] of p.table.entries()) {
        const tr = table.insertRow();
        for (const value of line) tr.append(cell(index ? "td" : "th", value));
      }
      table.parentNode.scrollLeft = 0;
    }
    view("preview");
    if (!modal.open) modal.showModal();
    modal.scrollTo(0,0);
  }

  function indexForHash() {
    const key = location.hash.toLowerCase();
    if (key === "#inputs") return rows.findIndex(r => r.id === "t02");
    return rows.findIndex(r => key === "#input-" + r.id);
  }
  function replace(hash) {
    try { history.replaceState(null, "", hash || location.pathname + location.search); }
    catch { location.hash = hash; }
  }
  function navigate(i) {
    const j = (i + rows.length) % rows.length;
    replace("#input-" + rows[j].id);
    render(j);
  }
  function route(before = "") {
    const i = indexForHash();
    if (i < 0) {
      if (large.open) large.close();
      if (modal.open) modal.close();
      return;
    }
    if (!modal.open) previousHash = before;
    if ($("viewer").open) $("viewer").close();
    if (large.open) large.close();
    if (i !== position || !modal.open) render(i);
  }
  el("choose").onchange = e => navigate(e.target.selectedIndex);
  el("prev").onclick = () => navigate(position - 1);
  el("next").onclick = () => navigate(position + 1);
  el("close").onclick = () => modal.close();
  modal.addEventListener("close", () => {
    if (!modal.open && indexForHash() >= 0) replace(previousHash);
  });
  modal.addEventListener("keydown", event => {
    if (event.target.closest("select,pre,.input-table-wrap") || event.altKey || event.metaKey || event.ctrlKey) return;
    if (event.key === "ArrowRight" || event.key === "ArrowLeft") {
      event.preventDefault();
      navigate(position + (event.key === "ArrowRight" ? 1 : -1));
    }
  });
  for (const dialog of [modal,large]) dialog.addEventListener("click", event => {
    if (event.target !== dialog) return;
    const r = dialog.getBoundingClientRect();
    if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) dialog.close();
  });
  window.addEventListener("hashchange", e => route(new URL(e.oldURL).hash));
  route();

  async function copy(value, label) {
    try {
      await navigator.clipboard.writeText(value);
      el("status").textContent = label + " copied.";
    } catch {
      const area = modal.appendChild(document.createElement("textarea"));
      area.value = value;
      area.select();
      const ok = document.execCommand("copy");
      area.remove();
      el("status").textContent = ok ? label + " copied." : "Select the text to copy it manually.";
    }
  }
  el("copy").onclick = () => copy(el("raw").textContent, currentView === "prompt" ? "Prompt" : "Answer");
  el("link").onclick = () => copy("https://code2bioinformatics.github.io/LLM2Bio/#input-" + rows[position].id, "Link");
  el("zip").onclick = async () => {
    const row = rows[position];
    el("zip").disabled = true;
    el("status").textContent = "Preparing " + row.id.toUpperCase() + "…";
    try {
      await window.downloadTaskInput(row, samples[row.id].prompt, imageURL);
      if (rows[position] === row) el("status").textContent = "Download ready. The ZIP contains only the input.";
    } catch {
      if (rows[position] === row) el("status").textContent = "Download unavailable. Open View files for the prompt and images.";
    } finally { el("zip").disabled = false; }
  };
})();
