(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const all = (selector) => Array.from(document.querySelectorAll(selector));
  const root = document.documentElement;
  const repo = "https://github.com/Code2Bioinformatics/LLM2Bio";
  const rows = window.L2B_INPUTS;
  const recipeIds = new Set(window.L2B_RESULTS.filter(row => row.recipe).map(row => row.id));
  // Keep bookmarked task, gallery and input links working independently of file names.
  const taskAliases = new Map(rows.filter(r => r.evidence_id && r.evidence_id !== r.id)
    .map(r => [r.evidence_id, r.id]));
  window.l2bTaskHash = hash => hash.toLowerCase().replace(
    /^(#(?:input-|gallery-)?)(t\d+)$/, (_, prefix, code) => prefix + (taskAliases.get(code) || code)
  );
  const svgNS = "http://www.w3.org/2000/svg";
  const make = (tag, text = "", className = "") => {
    const item = document.createElement(tag);
    if (text) item.textContent = text;
    if (className) item.className = className;
    return item;
  };

  // Navigation and preference controls.
  const bar = document.querySelector(".bar");
  const nav = all("#nav a");
  function theme() {
    const light = root.dataset.theme === "light";
    $("theme").setAttribute("aria-label", light ? "Use dark theme" : "Use light theme");
    $("theme").querySelector("use").setAttribute("href", light ? "#moon" : "#sun");
    document.querySelector('meta[name="theme-color"]').content = light ? "#f7faff" : "#080e1b";
    document.dispatchEvent(new Event("themechange"));
  }
  $("theme").onclick = () => {
    root.dataset.theme = root.dataset.theme === "light" ? "dark" : "light";
    try { localStorage.setItem("l2b-theme", root.dataset.theme); } catch {}
    theme();
  };
  theme();
  function toggleMenu(expand) {
    bar.classList.toggle("open", expand);
    $("menu").setAttribute("aria-expanded", String(expand));
    $("menu").setAttribute("aria-label", expand ? "Close navigation" : "Open navigation");
    if (expand) nav[0]?.focus({preventScroll:true});
  }
  $("menu").onclick = () => toggleMenu(!bar.classList.contains("open"));
  bar.querySelectorAll("a").forEach(a => a.addEventListener("click", () => toggleMenu(false)));
  document.addEventListener("click", (event) => {
    if (!bar.contains(event.target) && bar.classList.contains("open")) toggleMenu(false);
  });
  bar.addEventListener("focusout", event => {
    if (event.relatedTarget && !bar.contains(event.relatedTarget) && bar.classList.contains("open")) toggleMenu(false);
  });
  window.matchMedia("(max-width:760px)").addEventListener("change", () => toggleMenu(false));
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && bar.classList.contains("open")) {
      toggleMenu(false); $("menu").focus();
    }
  });
  function position() {
    bar.classList.toggle("down", scrollY > 12);
    const visible = nav.filter(a => document.querySelector(a.hash).getBoundingClientRect().top <= 130);
    const last = scrollY + innerHeight >= root.scrollHeight - 3 ? nav.at(-1) : visible.at(-1);
    for (const link of nav) {
      if (link === last) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    }
  }
  window.addEventListener("scroll", position, {passive:true});

  // The tab list supports pointer, keyboard and deep links.
  const tabs = all('[role="tab"]');
  function selectTab(chosen) {
    for (const tab of tabs) {
      const active = tab === chosen;
      tab.setAttribute("aria-selected", String(active));
      tab.tabIndex = active ? 0 : -1;
      $(tab.getAttribute("aria-controls")).hidden = !active;
    }
    if (chosen !== $("dtab")) $("movie").pause();
  }
  function choose(tab) {
    selectTab(tab);
    const fragment = "#" + tab.getAttribute("aria-controls");
    try { history.replaceState(null, "", fragment); } catch {}
  }
  for (const [i, tab] of tabs.entries()) {
    tab.onclick = () => choose(tab);
    tab.addEventListener("keydown", (event) => {
      const keys = {ArrowLeft:i-1, ArrowRight:i+1, Home:0, End:tabs.length-1};
      if (!Object.hasOwn(keys, event.key)) return;
      event.preventDefault();
      const next = tabs[(keys[event.key] + tabs.length) % tabs.length];
      choose(next); next.focus();
    });
  }
  selectTab(tabs[0]);

  // All 217 deduplicated bins remain browseable, including zero-total targets.
  const shares = window.L2B_SHARES;
  const colors = ["#75e0d2","#99b8ff","#d2a4f1","#ffc084"];
  const slider = $("bin");
  for (const [i, color] of colors.entries()) {
    const el = make("span"), swatch = make("i");
    swatch.style.background = color;
    el.append(swatch, "Cell " + (i + 1)); $("cell-key").append(el);
  }
  slider.max = shares.length;
  function shareChart() {
    const i = Number(slider.value) - 1, j = $("gene").selectedIndex;
    const item = shares[i];
    $("bin-label").textContent = "Bin " + (i + 1) + " / " + shares.length;
    slider.style.setProperty("--value", (i / (shares.length - 1)) * 100 + "%");
    $("prev-bin").disabled = i === 0;
    $("next-bin").disabled = i === shares.length - 1;
    const empty = item.measured[j].every(v => !v);
    $("case-note").textContent = empty ? "Zero total for this gene" : "Share of the bin total";
    const bars = $("bars");
    bars.replaceChildren();
    for (const [key, name] of [["measured","Measured"],["model","Model"],["ridge","Ridge"]]) {
      const row = make("div", "", "share-row"), stack = make("div", "", "stack");
      row.append(make("span", name), stack);
      if (!empty) {
        for (const [k, value] of item[key][j].entries()) {
          const pct = (value * 100).toFixed(1) + "%";
          const part = make("span", value > (innerWidth < 760 ? 0.18 : 0.105) ? pct : "");
          part.style.width = value * 100 + "%";
          part.style.background = colors[k];
          part.title = "Cell " + (k + 1) + " / " + pct;
          part.setAttribute("role", "img");
          part.setAttribute("aria-label", part.title);
          stack.append(part);
        }
      } else {
        stack.setAttribute("role", "img");
        stack.setAttribute("aria-label", "No measured molecules");
      }
      bars.append(row);
    }
  }
  slider.addEventListener("input", shareChart);
  $("gene").onchange = shareChart;
  $("prev-bin").onclick = () => { slider.stepDown(); shareChart(); };
  $("next-bin").onclick = () => { slider.stepUp(); shareChart(); };
  window.matchMedia("(max-width:760px)").addEventListener("change", shareChart);
  shareChart();

  // The two endpoints of every slope use the same section and spot sample.
  function slopes() {
    const svg = $("slope");
    function add(type, properties, title, parent = svg) {
      const el = document.createElementNS(svgNS, type);
      for (const [name, val] of Object.entries(properties)) el.setAttribute(name, val);
      if (title) el.textContent = title;
      parent.append(el);
      return el;
    }
    const {comparison,model} = window.L2B_LAYERS;
    const x1 = 100, x2 = 370, y = t => 16 + (0.9 - t) * 338;
    const font = {"font-size":14,"font-family":"var(--mono)",fill:"var(--dim)"};
    for (const tick of [0.4,0.5,0.6,0.7,0.8,0.9]) {
      const height = y(tick);
      add("line",{x1:40,x2:430,y1:height,y2:height,stroke:"var(--line)","stroke-dasharray":"3 5"});
      add("text",{...font,x:28,y:height+5,"text-anchor":"end"},tick.toFixed(1));
    }
    function draw(a, b, mean, i) {
      const y1 = y(a), y2 = y(b);
      const color = mean ? "var(--ink)" : (a > b ? "var(--peach)" : "var(--mint)");
      const g = add("g", {stroke:color,fill:color,opacity:mean ? 1 : 0.75});
      add("title", {}, (mean ? "Mean" : "Section " + (i+1)) + " / " + a.toFixed(4) + " to " + b.toFixed(4), g);
      add("line", {x1,x2,y1,y2,"stroke-width":mean ? 3.1 : 1.6}, "", g);
      for (const [cx, cy, v] of [[x1,y1,a],[x2,y2,b]]) {
        add("circle",{cx,cy,r:mean ? 5.5 : 3.3,stroke:"var(--panel)","stroke-width":1.2},"",g);
        if (mean) {
          add("text",{...font,x:cx === x1 ? cx-9 : cx+9,y:cy+5,
            "text-anchor":cx === x1 ? "end" : "start","font-size":17,"font-weight":700,
            fill:color,stroke:"var(--panel)","stroke-width":5,"paint-order":"stroke"},v.toFixed(4));
        }
      }
    }
    comparison.forEach((v,i) => draw(v, model[i], false, i));
    const avg = a => a.reduce((acc,x) => acc+x,0) / a.length;
    draw(avg(comparison),avg(model),true);
  }
  slopes();

  // Use textContent throughout so that a search string never becomes markup.
  function link(text, href) {
    const el = make("a", text, "inline");
    el.href = href;
    const icon = document.createElementNS(svgNS, "svg");
    const use = document.createElementNS(svgNS, "use");
    use.setAttribute("href", "#ext");
    icon.append(use); el.append(icon);
    return el;
  }
  function detail(row) {
    const item = make("details", "", "result");
    item.id = row.id;
    const head = make("summary");
    const title = make("span", "", "task");
    title.append(make("span", row.id.toUpperCase(), "figure-id"), row.title);
    const metric = make("span", row.metric, "metric");
    const arrow = make("b", row.direction === "higher" ? "↑" : "↓");
    arrow.title = row.direction + " is better"; metric.append(arrow);
    const model = make("span",row.model_display,"num mscore");
    const score = make("span",row.comparison_display,"num cscore");
    const label = make("span",row.comparison_name,"against");
    head.setAttribute("aria-label", [row.id.toUpperCase(),row.title,row.metric,arrow.title,
      "Model " + model.textContent,row.comparison_name + " " + score.textContent].join(", "));
    head.append(title,metric,model,score,label,make("span","","chevron"));
    const body = make("div","","details-body");
    const left = make("div"), right = make("div");
    left.append(make("h4",row.sample),make("p",row.description),make("p", "Related work · " + row.reference_method + " (" + row.reference_status + "). " + row.reference_gap));
    right.append(make("h4",row.comparison_name + " · " + row.comparison_type),
      make("p",row.control),make("p",row.limit),make("div","Model " + row.model.toFixed(8) + " / Comparison " + row.comparison.toFixed(8),"exact"));
    const links = make("div","","detail-links");
    links.append(link("Model input", "#input-" + row.id),
      link("Guide", $("guide-link").href + "#page=" + row.guide_page),
      link("Evidence",repo + "/blob/main/src/llm2bio/data/evidence/" + row.evidence_file),
      link("Source",row.source));
    if (row.comparison_file) links.append(link("Control",repo + "/blob/main/src/llm2bio/data/evidence/" + row.comparison_file));
    if (row.paper) links.append(link("Related work",row.paper));
    if (recipeIds.has(row.id)) links.append(link("Synthetic example",repo + "/tree/main/benchmarks/" + row.id));
    if (row.id === "t10") links.append(link("Velocity report", $("velocity-report").href));
    const extra = {t18:"atlas", t19:"dynamics", t21:"resolution"}[row.id];
    if (extra) links.append(link("Explore", "#" + extra));
    body.append(left,right,links); item.append(head,body);
    return item;
  }
  const families = ["All", ...new Set(rows.map(r => r.family))];
  let selected = "All";
  for (const name of families) {
    const button = make("button", name);
    button.onclick = () => { selected = name; filter(); };
    $("groups").append(button);
  }
  const tasks = rows.map(row => {
    const element = detail(row);
    $("table").append(element);
    return {row,element};
  });
  function filter() {
    const words = $("query").value.trim().toLowerCase().split(/\s+/);
    let n = 0;
    for (const {element,row} of tasks) {
      const index = [row.id,row.evidence_id,row.title,row.family,row.sample,row.model_input,row.comparison_name,
        row.metric,row.description,row.limit,row.comparison_type,row.question,row.mode,row.prepare,row.decode,
        {t11:"SVG",t12:"TVG",t08:"TLS",t10:"velocity",t02:"pseudotime",t23:"deconvolution"}[row.id]]
        .join(" ").toLowerCase();
      const match = (selected === "All" || row.family === selected) && words.every(v => index.includes(v));
      element.hidden = !match;
      if (match) n++;
    }
    for (const button of $("groups").children) button.setAttribute("aria-pressed", button.textContent === selected);
    $("shown").textContent = n ? n + " of " + rows.length + " tasks" : "No matches. Try another term or clear the filter.";
    document.querySelector(".table-head").hidden = !n;
  }
  $("query").addEventListener("input", filter);
  filter();

  function goToHash() {
    const hash = window.l2bTaskHash(location.hash);
    if (hash !== location.hash.toLowerCase()) {
      try { history.replaceState(null, "", hash); } catch {}
    }
    const key = hash.slice(1);
    const current = tasks.find(({row}) => row.id === key);
    const tab = tabs.find(t => t.getAttribute("aria-controls") === key);
    if (current) {
      selected = "All"; $("query").value = ""; filter();
      current.element.open = true;
      requestAnimationFrame(() => current.element.scrollIntoView({block:"start"}));
    } else if (tab) {
      selectTab(tab);
      requestAnimationFrame(() => document.querySelector(".tabs").scrollIntoView({block:"start"}));
    }
  }
  window.addEventListener("hashchange", goToHash);
  // A repeated link has no hashchange. Restore its row even after a manual
  // collapse, a filter change or a visit to a different part of the page.
  document.addEventListener("click", event => {
    if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const anchor = event.target.closest('a[href^="#"]');
    if (anchor && anchor.hash && anchor.hash === location.hash) goToHash();
  });
  goToHash(); position();
  for (const button of all("[data-copy]")) {
    button.onclick = async () => {
      const target = $(button.dataset.copy);
      let message;
      try {
        await navigator.clipboard.writeText(target.textContent);
        message = "Copied";
      } catch {
        const range = document.createRange();
        range.selectNodeContents(target);
        const selection = window.getSelection();
        selection.removeAllRanges(); selection.addRange(range);
        message = "Selected";
      }
      button.querySelector("use").setAttribute("href","#check");
      button.lastChild.nodeValue = " " + message;
      setTimeout(() => {
        button.querySelector("use").setAttribute("href","#copy");
        button.lastChild.nodeValue = " Copy";
      }, 1800);
    };
  }
})();
