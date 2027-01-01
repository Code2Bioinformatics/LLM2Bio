// Link the three measured RNA channels to the existing forebrain player.
(() => {
  "use strict";
  const stage = document.getElementById("flow");
  const markers = stage?.querySelector(".t19-markers");
  const whole = stage?.querySelector('[data-field="whole"]');
  const shade = document.getElementById("flow-shade");
  const data = window.L2B_FLOW;
  if (!markers || !whole || !shade || !data) return;

  const buttons = [...markers.querySelectorAll("button")];
  const date = document.getElementById("flow-date");
  const label = markers.querySelector(".t19-rna-title b");
  const note = markers.querySelector("p");
  const palette = ["#32528a","#1680cb","#17b4e2","#1bd2d9","#4aefd1","#91f1bc",
    "#d7ed8a","#ffcd71","#ffa064","#ff756c","#ffbacc","#fff2cf"];

  // The thumbnails always show an observed section. Like flow.js, use the
  // pooled, quantized RNA fields in bytes 6–8 of the nine-byte cell record.
  let shown = -1;
  function showSample() {
    const time = Number(date.textContent);
    const index = data.days.filter(day => day <= time).length - 1;
    if (index === shown || index < 0) return;
    const cells = atob(data.samples[index]);
    label.textContent = data.days[index];
    shown = index;
    buttons.forEach((button, group) => {
      const canvas = button.querySelector("canvas");
      const ctx = canvas.getContext("2d");
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      for (let i = 0; i < cells.length; i += 9) {
        const x = (cells.charCodeAt(i) + cells.charCodeAt(i+2) * 256) / 10000;
        const y = (cells.charCodeAt(i+1) + cells.charCodeAt(i+3) * 256) / 8000;
        const level = Math.sqrt(cells.charCodeAt(i+6+group) / 255);
        ctx.fillStyle = palette[Math.min(palette.length - 1, Math.floor(level * palette.length))];
        ctx.fillRect(x * canvas.width - 1, y * canvas.height - 1, 2, 2);
      }
    });
  }

  function sync() {
    const active = stage.classList.contains("is-detail") ? -1 : shade.selectedIndex - 2;
    buttons.forEach((button, i) => button.setAttribute("aria-pressed", active === i));
    note.hidden = active < 0;
  }
  buttons.forEach((button, i) => button.addEventListener("click", () => {
    const reset = button.getAttribute("aria-pressed") === "true";
    if (stage.classList.contains("is-detail")) whole.click();
    shade.selectedIndex = reset ? 0 : i + 2;
    shade.dispatchEvent(new Event("change", {bubbles:true}));
  }));
  stage.addEventListener("cell-view", sync);
  shade.addEventListener("change", sync);
  sync();
  markers.hidden = false;
  const visible = new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting) return;
    visible.disconnect();
    showSample();
    new MutationObserver(showSample).observe(date, {childList:true});
  }, {rootMargin:"350px"});
  visible.observe(stage);

  // Use the gallery's own day control to hold an actual model answer until
  // the reader chooses a new day or presses play. This clock is independent
  // of the 0.1-day animation above.
  const channel = document.getElementById("channel");
  const days = [...document.querySelectorAll("#daystrip button")];
  const middle = days[data.days.indexOf(10)];
  if (channel && middle) {
    days.forEach((button, i) => {
      const endpoint = i === 0 || i === days.length - 1;
      button.dataset.phase = endpoint ? "Input" : "Prediction";
      button.setAttribute("aria-label", button.textContent + (endpoint ? ", input map" : ", model prediction"));
    });
    channel.selectedIndex = 1;
    middle.click();
  }
})();
