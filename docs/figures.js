(() => {
  "use strict";
  const byId = id => document.getElementById(id);
  const buttons = [...document.querySelectorAll("#figures [data-plate]")];
  const dialog = byId("plate-viewer"), frame = byId("plate-scroll");
  const image = frame.querySelector("img");
  const levels = [1, 1.5, 2, 3, 4, 6, 8];
  let level = 0, ratio = 1, drag = null;
  // The overview reuses the open image, including in the single-file edition.
  const overview = document.createElement("div");
  overview.id = "plate-overview";
  overview.hidden = true;
  overview.innerHTML = '<button type="button" id="plate-map" aria-label="Center the enlarged view. Use the arrow keys to pan." aria-controls="plate-scroll"><img alt="" draggable="false"><i></i></button><span>Drag the figure or select an area above.</span>';
  dialog.append(overview);
  const map = byId("plate-map"), windowBox = map.querySelector("i");
  function updateMap() {
    if (overview.hidden) return;
    const {scrollLeft,scrollTop,clientWidth,clientHeight,scrollWidth,scrollHeight} = frame;
    windowBox.style.left = 100 * scrollLeft / scrollWidth + "%";
    windowBox.style.top = 100 * scrollTop / scrollHeight + "%";
    windowBox.style.width = 100 * clientWidth / scrollWidth + "%";
    windowBox.style.height = 100 * clientHeight / scrollHeight + "%";
  }
  frame.addEventListener("scroll", updateMap, {passive:true});
  function moveTo(u,v) {
    frame.scrollLeft = u * frame.scrollWidth - frame.clientWidth / 2;
    frame.scrollTop = v * frame.scrollHeight - frame.clientHeight / 2;
    updateMap();
  }
  function inspect(event) {
    const area = map.getBoundingClientRect();
    moveTo((event.clientX - area.left) / area.width, (event.clientY - area.top) / area.height);
  }
  map.onpointerdown = event => {
    if (event.button || !event.isPrimary) return;
    map.setPointerCapture(event.pointerId);
    inspect(event);
  };
  map.onpointermove = event => { if (map.hasPointerCapture(event.pointerId)) inspect(event); };
  map.onclick = event => { if (!event.detail) moveTo(.5,.5); };
  map.onkeydown = event => {
    const step = {ArrowLeft:[-1,0], ArrowRight:[1,0], ArrowUp:[0,-1], ArrowDown:[0,1]}[event.key];
    if (!step) return;
    event.preventDefault();
    frame.scrollBy(step[0] * frame.clientWidth / 4,step[1] * frame.clientHeight / 4);
  };
  function select(button) {
    for (const entry of buttons) {
      const current = entry === button;
      entry.setAttribute("aria-pressed", String(current));
      byId(entry.getAttribute("aria-controls")).hidden = !current;
    }
  }
  function resize(next, x = frame.clientWidth / 2, y = frame.clientHeight / 2) {
    const bounds = image.getBoundingClientRect(), area = frame.getBoundingClientRect();
    const u = bounds.width ? (area.left + x - bounds.left) / bounds.width : .5;
    const v = bounds.height ? (area.top + y - bounds.top) / bounds.height : .5;
    level = Math.max(0, Math.min(next, levels.length - 1));
    overview.hidden = level === 0;
    // Keep the same fit size when the overview takes a row from the viewport.
    const fit = Math.min(frame.offsetWidth, (frame.offsetHeight + overview.offsetHeight) * ratio);
    const width = Math.floor(fit * levels[level]);
    image.style.width = width + "px";
    image.style.height = Math.floor(width / ratio) + "px";
    frame.scrollLeft = u * width - x;
    frame.scrollTop = v * width / ratio - y;
    frame.classList.toggle("zoomed", level > 0);
    byId("plate-fit").textContent = level ? Math.round(levels[level] * 100) + "%" : "Fit";
    byId("plate-out").disabled = !level;
    byId("plate-in").disabled = level === levels.length - 1;
    updateMap();
  }
  for (const [i, button] of buttons.entries()) {
    const jump = () => {
      if (location.hash.toLowerCase() === "#fig-" + button.dataset.plate) {
        select(button);
        byId("figures").scrollIntoView({block:"start"});
      }
    };
    addEventListener("hashchange", jump);
    jump();
    button.onclick = () => select(button);
    button.onkeydown = event => {
      const step = {ArrowRight:1, ArrowLeft:-1}[event.key];
      if (!step) return;
      event.preventDefault();
      const target = buttons[(i + step + buttons.length) % buttons.length];
      select(target);
      target.focus({preventScroll:true});
    };
    const panel = byId(button.getAttribute("aria-controls"));
    panel.querySelector("button").onclick = () => {
      const source = panel.querySelector("img");
      byId("plate-name").textContent = button.querySelector("small").textContent;
      ratio = Number(source.getAttribute("width")) / Number(source.getAttribute("height"));
      dialog.style.setProperty("--plate-ratio",ratio);
      image.alt = source.alt;
      image.src = source.src;
      map.querySelector("img").src = source.src;
      dialog.showModal();
      // Wide figures open on the central panel on phones. Fit restores the
      // entire plate and the overview keeps the surrounding panels visible.
      resize(innerWidth <= 600 ? (ratio > 3 ? 3 : 2) : 0);
      moveTo(.5,.5);
    };
  }
  byId("plate-in").onclick = () => resize(level + 1);
  byId("plate-out").onclick = () => resize(level - 1);
  byId("plate-fit").onclick = () => resize(0);
  byId("plate-close").onclick = () => dialog.close();
  dialog.addEventListener("keydown", event => {
    if (["+","=","-","0"].includes(event.key) && !event.ctrlKey && !event.metaKey) {
      event.preventDefault();
      resize(event.key === "0" ? 0 : level + (event.key === "-" ? -1 : 1));
    }
  });
  window.addEventListener("resize", () => { if (dialog.open) resize(level); });
  // Touch devices use native scroll and momentum inside the enlarged figure.
  frame.onpointerdown = event => {
    if (!level || event.pointerType !== "mouse" || event.button !== 0) return;
    drag = [event.clientX + frame.scrollLeft, event.clientY + frame.scrollTop];
    frame.setPointerCapture(event.pointerId);
    frame.classList.add("dragging");
  };
  frame.onpointermove = event => {
    if (!drag) return;
    frame.scrollLeft = drag[0] - event.clientX;
    frame.scrollTop = drag[1] - event.clientY;
  };
  frame.onlostpointercapture = () => {
    drag = null;
    frame.classList.remove("dragging");
  };
  image.onclick = event => {
    if (level) return;
    const rect = frame.getBoundingClientRect();
    resize(3, event.clientX - rect.left, event.clientY - rect.top);
  };
})();
