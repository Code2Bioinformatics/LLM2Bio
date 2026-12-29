(() => {
  "use strict";
  const reduce = matchMedia("(prefers-reduced-motion: reduce)");
  const byId = id => document.getElementById(id);

  // Every player has a single clock. No catch-up frames on return to a tab.
  function playback({view, label, iconOnly=false, autoplay=false, delay, advance, onChange}) {
    const button = document.createElement("button");
    button.className = "life-toggle";
    button.type = "button";
    const text = document.createTextNode("");
    button.innerHTML = '<svg viewBox="0 0 20 20" aria-hidden="true"><path/></svg>';
    button.append(text);
    let running = autoplay && !reduce.matches;
    let visible = false;
    let held = false;
    let timer;
    function sync() {
      clearTimeout(timer);
      if (!running || !visible || held || document.hidden || document.querySelector("dialog[open]")) return;
      timer = setTimeout(() => {
        if (!view.closest("[hidden]") && !document.hidden && !document.querySelector("dialog[open]")) advance();
        sync();
      }, delay);
    }
    function set(value) {
      running = value;
      const caption = (value ? "Pause " : "Play ") + label;
      button.setAttribute("aria-label",caption);
      button.toggleAttribute("data-running",value);
      if (iconOnly) button.title = caption;
      else text.nodeValue = caption;
      button.querySelector("path").setAttribute("d",value ? "M5 4h3.5v12H5zm6.5 0H15v12h-3.5z" : "M6 3.5 16 10 6 16.5z");
      onChange?.(value);
      sync();
    }
    button.addEventListener("click", () => set(!running));
    set(running);
    const observer = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting && entry.intersectionRatio > 0;
      if (!autoplay && view.closest("[hidden]")) set(false);
      else sync();
    },{threshold:[0,.01]});
    observer.observe(view);
    const panel = view.closest('[role="tabpanel"]');
    if (panel) new MutationObserver(() => {
      if (panel.hidden && running) set(false);
    }).observe(panel,{attributes:true,attributeFilter:["hidden"]});
    document.addEventListener("visibilitychange",sync);
    reduce.addEventListener("change",event => { if (event.matches) set(false); });
    for (const modal of document.querySelectorAll("dialog")) {
      modal.addEventListener("close",sync);
      new MutationObserver(sync).observe(modal,{attributes:true,attributeFilter:["open"]});
    }
    return {
      button,
      stop:() => set(false),
      hold:value => {held = value; sync();}
    };
  }

  // The highlights move along the time ruler. The measured images never morph.
  const strip = document.querySelector(".paper-sequence");
  if (strip && !strip.classList.contains("life-ready")) {
    const days = Array.from(strip.querySelectorAll("a"));
    const caption = strip.querySelector("figcaption");
    if (days.length > 1 && caption) {
      const path = document.createElement("i");
      path.className = "life-path";
      path.setAttribute("aria-hidden","true");
      days[0].append(path);
      let current = 0, hover = -1, focus = -1;
      function illuminate(index, jump=false) {
        days.forEach((link,i) => link.classList.toggle("life-lit",i === index));
        path.classList.toggle("life-jump",jump);
        path.style.setProperty("--life-fraction",String(index / (days.length - 1)));
      }
      const player = playback({
        view:strip, label:"section highlights", iconOnly:true, autoplay:true, delay:2300,
        advance() {
          current = (current + 1) % days.length;
          illuminate(current,current === 0);
        }
      });
      function preview() {
        const active = focus >= 0 ? focus : hover;
        player.hold(active >= 0);
        illuminate(active < 0 ? current : active,true);
      }
      for (const [i,link] of days.entries()) {
        const halo = document.createElement("i");
        halo.className = "life-halo";
        halo.setAttribute("aria-hidden","true");
        link.prepend(halo);
        link.addEventListener("pointerenter",e => {
          if (e.pointerType === "mouse") {hover = i; preview();}
        });
        link.addEventListener("pointerleave",() => {hover = -1; preview();});
        link.addEventListener("focus",() => {if(link.matches(":focus-visible")) {focus = i; preview();}});
        link.addEventListener("blur",() => {focus = -1; preview();});
        link.addEventListener("click",() => {current = i; illuminate(i,true);});
      }
      caption.append(player.button);
      strip.classList.add("life-ready");
      illuminate(current,true);
    }
  }

  // Use the atlas renderer's own input event for all three masks and AP labels.
  const plane = byId("plane");
  const output = byId("plane-label");
  if (plane && output && !output.closest(".life-readout")) {
    const readout = document.createElement("div");
    readout.className = "life-readout";
    output.before(readout);
    let direction = 1, advancing = false;
    const player = playback({
      view:document.querySelector("#atlas .triptych"), label:"sections", delay:140,
      onChange(active) {
        if (active) output.setAttribute("aria-live","off");
        else output.removeAttribute("aria-live");
      },
      advance() {
        if (plane.valueAsNumber >= Number(plane.max)) direction = -1;
        if (plane.valueAsNumber <= Number(plane.min)) direction = 1;
        advancing = true;
        try {
          if (direction > 0) plane.stepUp();
          else plane.stepDown();
          plane.dispatchEvent(new Event("input",{bubbles:true}));
        } finally { advancing = false; }
      }
    });
    readout.append(output,player.button);
    for (const event of ["input","pointerdown","keydown"]) {
      plane.addEventListener(event,() => {if (!advancing) player.stop();});
    }
    for (const button of [byId("prev-plane"),byId("next-plane")]) {
      button.addEventListener("click",player.stop);
    }
  }

  // Delegate to the existing single-gene selectors. Manual selection always wins.
  const list = byId("marker-list");
  if (list && !list.closest(".life-genes") && list.children.length > 1) {
    const controls = document.createElement("div");
    controls.className = "life-genes";
    list.before(controls);
    const genes = Array.from(list.querySelectorAll("button")).slice(1);
    const image = byId("marker-image");
    const maps = [];
    let advancing = false;
    const player = playback({
      view:byId("marker-panel"), label:"genes", delay:2250,
      onChange(active) {
        if (!active || maps.length) return;
        for (const gene of genes) {
          const frame = new Image();
          frame.src = image.src.replace(/osm-[^/]+\.webp/, "osm-" + gene.textContent + ".webp");
          maps.push(frame);
        }
      },
      advance() {
        const index = genes.findIndex(b => b.getAttribute("aria-pressed") === "true");
        const next = (index + 1) % genes.length;
        if (!maps[next].complete) return;
        if (!maps[next].naturalWidth) {player.stop(); return;}
        advancing = true;
        try {genes[next].click();}
        finally {advancing = false;}
      }
    });
    controls.append(list,player.button);
    list.addEventListener("click",e => {if(!advancing && e.target.closest("button")) player.stop();});
  }
})();
