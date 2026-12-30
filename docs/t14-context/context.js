"use strict";

const el = id => document.getElementById(id);
const arms = { A: "Table", I: "Aligned map", J: "Shuffled map", B: "Grid image", D: "Grid digits" };
const pairs = ["I-A", "I-J", "J-A", "B-D", "B-A", "D-A"];
const passes = [1, 2, 3];
const sections = Array.from({ length: 8 }, (_, i) => "R" + (i + 1));
const groups = { All: sections, D1: sections.slice(0, 4), D2: sections.slice(4) };
const mean = xs => xs.reduce((sum, v) => sum + v, 0) / xs.length;
const pct = n => (100 * n + 1e-10).toFixed(2) + "%";
const code = pair => pair.replace("-", " − ");
const sign = n => Math.abs(n) < 1e-12 ? 0 : Math.sign(n);
const tone = n => ["down", "tie", "up"][sign(n) + 1];
const signed = (v, places = 4) => (sign(v) > 0 ? "+" : sign(v) < 0 ? "−" : "") + Math.abs(v).toFixed(places);
const selectedPasses = () => el("pass").value === "all" ? passes : [+el("pass").value];
const label = (r, key = "reference") => groups.D2.includes(r.section) && r[key] === "L3" ? "L2/3" : r[key];
const hits = (r, a, readings) => readings.filter(i => r[a + i] === r.reference).length;

function parse(text) {
  // The checked-in schema contains only unquoted codes, integers and layer names.
  const [header, ...lines] = text.trim().split(/\r?\n/);
  const fields = ["spot", "section", "x_pct", "y_pct", "reference", "boundary",
    ...Object.keys(arms).flatMap(a => passes.map(i => a + i))];
  if (header !== fields.join(",") || lines.length !== 192) throw Error("Incomplete prediction file");
  const rows = lines.map(line => {
    const values = line.split(",");
    if (values.length !== fields.length || !/^[A-Z0-9,]+$/.test(line)) throw Error("Invalid record");
    return Object.fromEntries(fields.map((k, i) => [k, values[i]]));
  });
  const ids = new Set(rows.map(r => r.spot));
  for (let i = 1; i <= 192; i++) {
    if (!ids.has("T" + String(i).padStart(3, "0"))) throw Error("Unexpected spot IDs");
  }
  for (const section of sections) {
    const part = rows.filter(r => r.section === section);
    const allowed = ["L1", "L2", "L3", "L4", "L5", "L6", "WM"].slice(groups.D1.includes(section) ? 0 : 2);
    if (part.length !== allowed.length * 4 || allowed.some(y => part.filter(r => r.reference === y).length !== 4)) {
      throw Error("Incomplete section");
    }
    for (const row of part) {
      if (!/^[01]$/.test(row.boundary) || ![row.x_pct, row.y_pct].every(v => /^\d+$/.test(v) && +v <= 100) ||
          fields.slice(6).some(k => !allowed.includes(row[k]))) throw Error("Invalid prediction or spot metadata");
    }
  }
  return rows;
}

// Average within each section and pass first, so that a 28-spot section
// and a 20-spot section contribute the same weight.
function scores(rows) {
  const values = new Map();
  for (const section of sections) {
    const subset = rows.filter(r => r.section === section);
    const layers = [...new Set(subset.map(r => r.reference))];
    for (const a of Object.keys(arms)) {
      for (const i of passes) {
        const f1 = layers.map(y => {
          const ref = subset.filter(r => r.reference === y);
          const predicted = subset.filter(r => r[a + i] === y);
          return 2 * ref.filter(r => r[a + i] === y).length / (ref.length + predicted.length);
        });
        values.set(section + a + i, mean(f1));
      }
    }
  }
  return (a, sample, readings) => mean(sample.flatMap(s => readings.map(i => values.get(s + a + i))));
}

function transitions(rows, [a, , b], readings) {
  let gained = 0, lost = 0, both = 0, wrong = 0, switched = 0;
  for (const r of rows) {
    for (const i of readings) {
      const after = r[a + i] === r.reference;
      const before = r[b + i] === r.reference;
      if (after && before) both++;
      else if (after) gained++;
      else if (before) lost++;
      else {
        wrong++;
        if (r[a + i] !== r[b + i]) switched++;
      }
    }
  }
  return { gained, lost, both, wrong, switched, net: gained - lost, n: rows.length * readings.length };
}

function overview(rows, f1) {
  const x = value => (value - .68) * 500;
  const ticks = [.68, .72, .76, .80, .84, .88].map(v =>
    `<span style="left:${x(v)}%">${v.toFixed(2)}</span>`).join("");
  const heading = `<div class="score heading"><span>Input</span><span class="scale">${ticks}</span>
    <span>Macro F1</span><span>Correct</span><span>Accuracy</span><span>Agreement</span></div>`;
  el("all-scores").innerHTML = heading + Object.entries(arms).map(([a, name]) => {
    const runs = passes.map(i => f1(a, sections, [i]));
    const average = f1(a, sections, passes);
    const lo = x(Math.min(...runs)), hi = x(Math.max(...runs));
    const correct = rows.reduce((total, r) => total + hits(r, a, passes), 0);
    const agreement = mean(rows.map(r => mean([[1, 2], [1, 3], [2, 3]].map(
      ([i, j]) => +(r[a + i] === r[a + j])))));
    return `<div class="score" data-arm="${a}">
      <span class="arm"><b>${a}</b>${name}</span>
      <span class="ruler" title="${runs.map(v => v.toFixed(4)).join(' · ')}">
        <i style="left:${lo}%;width:${hi - lo}%"></i><b style="left:${x(average)}%"></b>
        <span class="sr-only">Pass scores ${runs.map(v => v.toFixed(4)).join(", ")}</span></span>
      <strong>${average.toFixed(4)}</strong><span>${correct}/576</span>
      <span>${pct(correct / 576)}</span><span>${pct(agreement)}</span></div>`;
  }).join("");
  for (const pair of pairs) {
    const [a, , b] = pair;
    const delta = f1(a, sections, passes) - f1(b, sections, passes);
    el("pair").add(new Option(`${code(pair)}  ·  ${arms[a]} vs ${arms[b]}`, pair));
    const button = document.createElement("button");
    button.dataset.pair = pair;
    button.innerHTML = `<b>${code(pair)}</b><span>${arms[a]} <br>vs ${arms[b]}</span>
      <strong class="${tone(delta)}">${signed(delta)}</strong>`;
    button.addEventListener("click", () => {
      el("pair").value = pair;
      el("pair").dispatchEvent(new Event("change"));
    });
    el("comparisons").append(button);
  }
  Object.entries({ All: "All sections", D1: "Donor 1", D2: "Donor 2" })
    .forEach(([key, name]) => el("scope").add(new Option(name, key)));
  for (const s of sections) el("scope").add(new Option(s + " · " + (groups.D1.includes(s) ? "D1" : "D2"), s));
}

function showComparison(subset, pair, sample, readings, f1) {
  const [a, , b] = pair;
  const delta = (ss, rr) => f1(a, ss, rr) - f1(b, ss, rr);
  const diff = delta(sample, readings);
  const t = transitions(subset, pair, readings);
  const scope = el("scope").value;
  document.querySelectorAll("[data-pair]").forEach(button => {
    button.setAttribute("aria-pressed", button.dataset.pair === pair);
  });
  el("outcome").innerHTML = `<div><div class="tag">${code(pair)} &nbsp; / &nbsp; Δ macro F1</div>
    <strong class="${tone(diff)}">${signed(diff)}</strong></div>
    <div><h3>${arms[a]} ${f1(a, sample, readings).toFixed(4)} <small>vs</small> ${arms[b]} ${f1(b, sample, readings).toFixed(4)}</h3>
    <p>${subset.length} spots · ${t.n} paired judgments · <b class="${tone(t.net)}">${signed(t.net, 0)} net correct</b></p></div>`;
  const allGroups = [...Object.entries(groups), ...sections.map(s => [s, [s]])];
  el("sections").innerHTML = allGroups.map(([group, ss]) => {
    const d = delta(ss, readings);
    return `<button type="button" class="section-row ${tone(d)}" data-group="${group}" aria-pressed="${scope === group}">
      <b>${group}</b><span class="trackbar"><i style="left:${50 + Math.min(0, d) * 125}%;width:${Math.abs(d) * 125}%"></i></span>
      <strong>${signed(d)}</strong></button>`;
  }).join("");
  const loo = sections.map(omit => delta(sections.filter(s => s !== omit), readings));
  el("omit").textContent = `Omitting one of the eight sections at a time gives ${signed(Math.min(...loo))} to ${signed(Math.max(...loo))} for this reading. Bars share a scale from −0.40 to +0.40.`;
  el("counts-caption").textContent = `${arms[b]} → ${arms[a]} · ${t.n} matched judgments`;
  const counts = [["Corrected", t.gained, "up"], ["Introduced", t.lost, "down"],
    ["Both correct", t.both, "tie"], ["Both wrong", t.wrong, "tie"]];
  el("changes").innerHTML = counts.map(([title, n, cls]) =>
    `<div class="count ${cls}"><span>${title}</span><div class="rail"><i style="width:${n / t.n * 100}%"></i></div><b>${n}</b></div>`
  ).join("") + `<p class="caption">Different labels among joint errors &nbsp; ${t.switched}</p>`;
  el("readings").innerHTML = `<table><thead><tr><th>Pass</th><th>${a} F1</th><th>${b} F1</th><th>Δ F1</th><th>Net</th></tr></thead><tbody>` +
    passes.map(i => {
      const d = delta(sample, [i]);
      return `<tr class="${readings.length === 1 && readings[0] === i ? 'current' : ''}"><th>${i}</th>
        <td>${f1(a, sample, [i]).toFixed(4)}</td><td>${f1(b, sample, [i]).toFixed(4)}</td>
        <td class="${tone(d)}">${signed(d)}</td><td>${signed(transitions(subset, pair, [i]).net, 0)}</td></tr>`;
    }).join("") + "</tbody></table>";
}

function showLayers(subset, pair, readings) {
  const [a, , b] = pair;
  const strata = ["L1", "L2", "L3", "L2/3", "L4", "L5", "L6", "WM"].map(
    y => [y, subset.filter(r => label(r) === y)]);
  strata.push(["Interior", subset.filter(r => r.boundary === "0")],
    ["Boundary", subset.filter(r => r.boundary === "1")]);
  el("by-layer").innerHTML = `<table><thead><tr><th>Group</th><th>Calls</th><th>${b} correct</th><th>${a} correct</th>
    <th class="up">Gained</th><th class="down">Lost</th><th>Net</th></tr></thead><tbody>` +
    strata.filter(([, rows]) => rows.length).map(([name, rows]) => {
      const t = transitions(rows, pair, readings);
      return `<tr><th>${name}</th><td>${t.n}</td><td>${t.both + t.lost}</td><td>${t.both + t.gained}</td>
        <td class="up">${t.gained}</td><td class="down">${t.lost}</td>
        <td class="${tone(t.net)}">${signed(t.net, 0)}</td></tr>`;
    }).join("") + "</tbody></table>";
}

const moduleNames = ["L4", "WM", "L1", "L5", "L2", "L6", "L3"];

function attachMarkers(rows, csv) {
  const [header, ...lines] = csv.trim().split(/\r?\n/);
  const fields = ["spot", ...["table", "grid"].flatMap(src => moduleNames.map((_, i) => src + "_M" + (i + 1)))];
  if (header !== fields.join(",") || lines.length !== rows.length) throw Error("Incomplete markers");
  const pending = new Map(rows.map(r => [r.spot, r]));
  const result = lines.map(line => {
    const [id, ...raw] = line.split(",");
    const row = pending.get(id);
    if (!pending.delete(id) || raw.length !== 14 ||
        raw.some((v, i) => !/^\d+$/.test(v) || +v > (i < 7 ? 100 : 9))) throw Error("Invalid marker scores");
    const modules = moduleNames.map((name, i) => ({
      name, table: +raw[i], grid: +raw[i + 7],
      allowed: groups.D1.includes(row.section) || !["L1", "L2"].includes(name),
    }));
    const eligible = modules.filter(m => m.allowed);
    const top = src => Math.max(...eligible.map(m => m[src]));
    const truth = eligible.find(m => m.name === row.reference);
    const table = top("table"), grid = top("grid");
    const stratum = truth.table === table ? (truth.grid === grid ? "both" : "table_only")
      : (truth.grid === grid ? "grid_only" : "neither");
    return [row, { modules, table, grid, stratum }];
  });
  // Attach only after validating the complete, one-to-one join.
  for (const [row, data] of result) row.markers = data;
}

function showMarkerGroups(subset, pair, readings) {
  const [a, , b] = pair;
  el("marker-note").textContent = `${b} → ${a} · Gains are shown out of ${b} errors and losses out of correct ${b} calls. A dash means no eligible calls. This table follows the filters above.`;
  const ratio = (x, n) => n ? x + "/" + n : "–";
  const names = { both: "Both", table_only: "Table only", grid_only: "Grid only", neither: "Neither" };
  el("marker-groups").innerHTML = `<table><thead><tr><th>Highest in</th><th>Spots</th>
    <th>${b} correct</th><th>${a} correct</th><th class="up">Gained</th><th class="down">Lost</th><th>Net</th>
    </tr></thead><tbody>` + Object.entries(names).map(([key, title]) => {
    const rows = subset.filter(r => r.markers.stratum === key);
    const t = transitions(rows, pair, readings);
    const before = t.both + t.lost;
    return `<tr data-stratum="${key}"><th>${title}</th><td>${rows.length}</td>
      <td>${ratio(before, t.n)}</td><td>${ratio(t.both + t.gained, t.n)}</td>
      <td class="up">${ratio(t.gained, t.n - before)}</td><td class="down">${ratio(t.lost, before)}</td>
      <td class="${tone(t.net)}">${t.n ? signed(t.net, 0) : "–"}</td></tr>`;
  }).join("") + "</tbody></table>";
}

function showMixture(row) {
  el("mix-card").hidden = !row?.markers;
  if (!row?.markers) return;
  const data = row.markers;
  const input = el("weight");
  el("mix-id").textContent = `${row.spot} · ${row.section} · Reference ${label(row)}`;
  function update() {
    const w = +input.value;
    input.style.setProperty("--value", w + "%");
    el("table-weight").textContent = "Table " + w + "%";
    el("grid-weight").textContent = "Grid " + (100 - w) + "%";
    // Integer numerators preserve ties at every slider position.
    const scores = data.modules.map(m => 9 * w * m.table + 100 * (100 - w) * m.grid);
    const high = Math.max(...scores.filter((_, i) => data.modules[i].allowed));
    const winners = data.modules.filter((m, i) => m.allowed && scores[i] === high);
    const hit = winners.some(m => m.name === row.reference);
    const display = m => groups.D2.includes(row.section) && m.name === "L3" ? "L2/3" : m.name;
    const mark = (v, best) => (best ? "★ " : "") + v;
    el("mix-result").textContent = winners.map(display).join(" · ") +
      (hit ? " · Includes the reference" : " · Misses the reference");
    el("mix-result").className = hit ? "up" : "down";
    el("mix-table").innerHTML = `<table><thead><tr><th>Module</th><th>Layer</th>
      <th>Table</th><th>Grid</th><th>Mix</th></tr></thead><tbody>` + data.modules.map((m, i) => {
      const cls = !m.allowed ? "dimmed" : m.name === row.reference ? "current" : "";
      return `<tr class="${cls}"><th>M${i + 1}</th><td>${display(m)}</td>
        <td>${mark(m.table, m.allowed && m.table === data.table)}</td>
        <td>${mark(m.grid, m.allowed && m.grid === data.grid)}</td>
        <td>${m.allowed ? mark(pct(scores[i] / 90000), scores[i] === high) : "–"}</td></tr>`;
    }).join("") + "</tbody></table>";
  }
  input.oninput = update;
  update();
}

function showSpots(subset, pair, sample, readings) {
  const [a, , b] = pair;
  const change = r => hits(r, a, readings) - hits(r, b, readings);
  const filters = { all: "All", up: "▲ More", tie: "○ Same", down: "▼ Fewer" };
  const filter = (r, key) => key === "all" || tone(change(r)) === key;
  const byId = new Map(subset.map(r => [r.spot, r]));
  const select = el("spot");

  function inspect(id) {
    const row = byId.get(id);
    select.value = id;
    document.querySelectorAll("[data-spot]").forEach(node => {
      node.setAttribute("aria-pressed", node.dataset.spot === id);
    });
    showMixture(row);
    if (!row) {
      el("detail").textContent = "No spots match this filter.";
      return;
    }
    const cells = Object.entries(arms).map(([arm, name]) =>
      `<tr><th>${arm} · ${name}</th>` + passes.map(i => {
        const right = row[arm + i] === row.reference;
        return `<td class="${right ? 'up' : 'down'} ${readings.includes(i) ? '' : 'dimmed'}">${label(row, arm + i)} ${right ? '✓' : '×'}</td>`;
      }).join("") + "</tr>").join("");
    el("detail").innerHTML = `<h3>${row.section} · ${row.spot}</h3>
      <p>Reference <b>${label(row)}</b> · ${row.boundary === "1" ? "Boundary" : "Interior"}</p>
      <p class="${tone(change(row))}">${code(pair)} &nbsp; Net correct &nbsp; ${signed(change(row), 0)}</p>
      <table><thead><tr><th>Input</th><th>Pass 1</th><th>Pass 2</th><th>Pass 3</th></tr></thead><tbody>${cells}</tbody></table>
      <p class="caption">✓ Correct &nbsp; × Incorrect · All passes shown</p>`;
  }

  function draw(key) {
    const selected = subset.filter(r => filter(r, key));
    const previous = select.value;
    select.replaceChildren(...selected.map(r => new Option(`${r.spot} · ${r.section} · ${label(r)}`, r.spot)));
    select.disabled = !selected.length;
    el("spot-filter").innerHTML = Object.entries(filters).map(([k, title]) =>
      `<button type="button" class="${k}" data-filter="${k}" aria-pressed="${k === key}">${title} ${subset.filter(r => filter(r, k)).length}</button>`
    ).join("");
    el("maps-grid").innerHTML = sample.map(s => {
      const index = sections.indexOf(s);
      const points = selected.filter(r => r.section === s);
      const symbols = points.map(r => {
        const title = `${r.spot} · ${label(r)} · ${signed(change(r), 0)}`;
        return `<button type="button" tabindex="-1" data-spot="${r.spot}" class="pin ${tone(change(r))}"
          title="${title}" aria-label="${title}" style="left:${r.x_pct}%;top:${r.y_pct}%"></button>`;
      }).join("");
      return `<figure><figcaption class="between"><b>${s}</b><span>${points.length} ${points.length === 1 ? "spot" : "spots"}</span></figcaption>
        <div class="tissue" style="--xp:${(index % 4) * 100 / 3}%;--yp:${index < 4 ? 0 : 100}%">${symbols}</div></figure>`;
    }).join("");
    inspect(selected.find(r => r.spot === previous)?.spot || selected[0]?.spot || "");
  }

  select.onchange = () => inspect(select.value);
  el("maps-grid").onclick = event => {
    const target = event.target.closest("[data-spot]");
    if (target) inspect(target.dataset.spot);
  };
  el("spot-filter").onclick = event => {
    const button = event.target.closest("[data-filter]");
    if (button) {
      const key = button.dataset.filter;
      draw(key);
      document.querySelector(`[data-filter="${key}"]`).focus({ preventScroll: true });
    }
  };
  draw("all");
}

function start(rows) {
  const f1 = scores(rows);
  overview(rows, f1);
  function refresh() {
    const scope = el("scope").value;
    const pair = el("pair").value;
    const sample = groups[scope] || [scope];
    const readings = selectedPasses();
    const subset = rows.filter(r => sample.includes(r.section));
    showComparison(subset, pair, sample, readings, f1);
    showLayers(subset, pair, readings);
    if (rows[0].markers) showMarkerGroups(subset, pair, readings);
    const filter = rows[0].markers ? el("peak-filter").value : "all";
    const selected = filter === "all" ? subset : subset.filter(r => r.markers.stratum === filter);
    showSpots(selected, pair, sample, readings);
  }
  for (const id of ["pair", "scope", "pass", "peak-filter"]) el(id).addEventListener("change", refresh);
  el("sections").onclick = event => {
    const row = event.target.closest("[data-group]");
    if (row) {
      const group = row.dataset.group;
      el("scope").value = group;
      refresh();
      document.querySelector(`[data-group="${group}"]`).focus({ preventScroll: true });
    }
  };
  function reset(scope, peak = "all", weight = 50) {
    el("peak-filter").value = peak;
    el("weight").value = weight;
    el("pair").value = "I-A";
    el("scope").value = scope;
    el("pass").value = "all";
    refresh();
  }
  el("reset").onclick = () => reset("All");
  if (rows[0].markers) {
    el("atlas-tools").hidden = false;
    el("neither").disabled = false;
    el("neither").onclick = () => {
      reset("All", "neither");
      el("peak-filter").focus({ preventScroll: true });
      el("atlas-tools").scrollIntoView();
    };
    for (const button of document.querySelectorAll("[data-case]")) {
      button.onclick = () => {
        const blend = button.dataset.case === "T114";
        reset("All", "neither", blend ? 88 : 50);
        el("spot").value = button.dataset.case;
        el("spot").dispatchEvent(new Event("change"));
        (blend ? el("weight") : el("spot")).focus({ preventScroll: true });
        (blend ? el("mix-card") : el("spot")).scrollIntoView();
      };
    }
  }
  el("exception").onclick = () => {
    reset("R6");
    el("outcome").scrollIntoView();
  };
  refresh();
}

el("theme").onclick = () => {
  const root = document.documentElement;
  root.dataset.theme = root.dataset.theme === "light" ? "dark" : "light";
  try { localStorage.setItem("l2b-theme", root.dataset.theme); } catch {}
};
for (const tab of document.querySelectorAll("[data-example]")) {
  tab.onclick = () => {
    for (const item of document.querySelectorAll("[data-example]")) {
      el(item.dataset.example).hidden = item !== tab;
      item.setAttribute("aria-pressed", item === tab);
    }
  };
}

function inspectGrid(text) {
  const lines = text.split(/\r?\n/);
  if (lines.length !== 16 || lines.some(row => !/^[.0-9]{16}$/.test(row))) throw Error("Invalid grid");
  const values = lines.join("");
  const views = document.querySelectorAll(".grid-view");
  el("digits").innerHTML = Array.from(values, v => `<span>${v}</span>`).join("");
  let row = 0, col = 0;
  function show(x, y) {
    col = Math.min(15, Math.max(0, x));
    row = Math.min(15, Math.max(0, y));
    el("grids").style.setProperty("--col", col * 6.25 + "%");
    el("grids").style.setProperty("--row", row * 6.25 + "%");
    const v = values[row * 16 + col];
    el("cell-info").textContent = `Row ${row + 1} · Column ${col + 1} · ${v === "." ? "Empty" : "Value " + v}`;
  }
  for (const view of views) {
    view.onpointermove = view.onpointerdown = event => {
      const rect = view.getBoundingClientRect();
      show(Math.floor(16 * (event.clientX - rect.x) / rect.width),
           Math.floor(16 * (event.clientY - rect.y) / rect.height));
    };
  }
  views[0].onkeydown = event => {
    const move = { ArrowRight: [1, 0], ArrowLeft: [-1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[event.key];
    if (move) {
      event.preventDefault();
      show(col + move[0], row + move[1]);
    }
  };
  show(6, 8);
}

async function load(file) {
  const response = await fetch(file);
  if (!response.ok) throw Error("Unavailable " + file);
  return response.text();
}

Promise.all([load("spots.csv"), load("m1-d.txt"), load("markers.csv").catch(() => "")]).then(([csv, grid, markers]) => {
  inspectGrid(grid.trim());
  const rows = parse(csv);
  try {
    attachMarkers(rows, markers);
  } catch {
    el("marker-caption").textContent = "Marker data unavailable. The original spot analysis is still available.";
    el("neither").hidden = true;
  }
  start(rows);
}).catch(() => {
  el("load-status").hidden = false;
  el("load-status").innerHTML = 'Could not load the data. Use a local web server or <a href="figures.pdf">read the PDF</a>.';
});
