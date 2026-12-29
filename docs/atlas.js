// Project the released T18 volume directly. Only the scatter display is sampled.
(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const [planes, height, width] = window.L2B_VOLUME.shape;
  const stride = height * width;
  const colors = ["#7798bf", "#ffb45c", "#fb8396", "#43dfcb", "#c199ff", "#72a3ff"];
  const names = ["Brain", "Olfactory areas", "Striatum", "Hippocampal formation", "Thalamus", "Cerebellum"];

  function unpack(text) {
    const bytes = atob(text);
    const volume = new Uint8Array(planes * stride);
    let cursor = 0;
    for (let i = 0; i < bytes.length; i += 2) {
      const next = cursor + bytes.charCodeAt(i);
      volume.fill(bytes.charCodeAt(i + 1), cursor, next);
      cursor = next;
    }
    if (cursor !== volume.length) throw new Error("Invalid atlas array length");
    return volume;
  }
  const masks = {};
  for (const [key, value] of Object.entries(window.L2B_VOLUME.masks)) masks[key] = unpack(value);

  // Draw each bit independently, with the final bit visible where masks overlap.
  const panel = $("plane");
  function plane() {
    const n = Number(panel.value);
    const anchor = n % 8 === 0;
    const state = anchor ? "supplied" : "hidden";
    $("model-title").textContent = anchor ? "Model input" : "Model estimate";
    $("field-title").textContent = anchor ? "Interpolation input" : "Distance interpolation";
    $("plane-label").textContent = "AP " + (n + 2) + " / " + state;
    panel.setAttribute("aria-valuetext", "Atlas plane " + (n + 2) + ", " + state);
    panel.style.setProperty("--value", n / (planes - 1) * 100 + "%");
    $("prev-plane").disabled = n === 0;
    $("next-plane").disabled = n === planes - 1;
    for (const [key, data] of Object.entries(masks)) {
      const view = $("view-" + key);
      const ctx = view.getContext("2d");
      ctx.clearRect(0, 0, view.width, view.height);
      const scale = view.width / width;
      for (let i = 0; i < stride; i++) {
        const bits = data[n * stride + i];
        if (bits === 0) continue;
        const x = (i % width) * scale, y = Math.floor(i / width) * scale;
        ctx.fillStyle = colors[31 - Math.clz32(bits)];
        ctx.fillRect(x, y, scale, scale);
      }
    }
  }
  for (const [i, name] of names.entries()) {
    const entry = document.createElement("span");
    const marker = document.createElement("i");
    marker.style.background = colors[i];
    entry.append(marker, name);
    $("anatomy").append(entry);
  }
  panel.addEventListener("input", plane);
  $("prev-plane").onclick = () => { panel.stepDown(); plane(); };
  $("next-plane").onclick = () => { panel.stepUp(); plane(); };
  plane();

  // Seeded sub-voxel jitter keeps the dot pattern fixed under rotation.
  const cloud = $("cloud");
  const context = cloud.getContext("2d");
  const W = cloud.width, H = cloud.height;
  const data = masks.model;
  const dots = [];
  let seed = 4162026;
  function random() {
    seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
    return seed / 4294967296;
  }
  const offsets = [-1, 1, -width, width, -stride, stride];
  for (let i = 0; i < data.length; i++) {
    let bits = data[i];
    if (!bits) continue;
    const ap = Math.floor(i / stride), dv = Math.floor((i % stride) / width), ml = i % width;
    for (let j = 0; j < 6; j++, bits >>= 1) {
      if (!(bits & 1)) continue;
      const bit = 1 << j;
      const faces = offsets.reduce((sum, delta) => sum + ((data[i + delta] & bit) === 0), 0);
      const surface = faces > 0;
      // A translucent shell lets the five anatomical regions stay visible.
      if (!surface && (!j || random() > 0.09)) continue;
      if (j === 0 && !ap) continue;
      const count = surface && (j || ap % 4 === 0) ? 2 : 1;
      for (let q = 0; q < count; q++) {
        const noise = random();
        dots.push(ap - 64 + random() - 0.5, dv - 40 + random() - 0.5,
          ml - 56.5 + random() - 0.5, j,
          (surface ? 0.57 + 0.24 * Math.min(faces, 2) : 0.29) * (0.29 + 0.94 * noise),
          0.92 + 0.95 * random());
      }
    }
  }
  const points = new Float32Array(dots);
  dots.length = 0;
  // Additive or subtractive projection in a bounded pixel buffer. The projection
  // changes only on interaction and needs neither a GPU nor an online service.
  const projected = new Float32Array(W * H * 3);
  const buffer = context.createImageData(W, H);
  const darkPalette = [[45,109,198],[255,154,55],[253,80,93],[14,230,184],[146,84,255],[80,132,255]];
  const lightPalette = [[89,60,30],[15,125,238],[4,194,149],[253,74,86],[117,153,15],[194,116,8]];
  const initial = [-0.64, -0.44, -0.12];
  let [yaw, pitch, roll] = initial;
  function project() {
    const light = document.documentElement.dataset.theme === "light";
    const palette = light ? lightPalette : darkPalette;
    const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
    const cr = Math.cos(roll), sr = Math.sin(roll);
    projected.fill(0);
    const scale = Math.min(W / 157, H / (117 + 26 * Math.abs(sp)));
    for (let i = 0; i < points.length; i += 6) {
      const a = points[i], b = points[i+1], c = points[i+2];
      const h = a * cy - c * sy, d = a * sy + c * cy;
      const v = b * cp - d * sp, depth = d * cp + b * sp;
      const zoom = scale * 480 / (480 - depth);
      const x = W / 2 + (h * cr - v * sr) * zoom;
      const y = H / 2 - 1 + (h * sr + v * cr) * zoom;
      const layer = points[i+3];
      const rgb = palette[layer];
      const intensity = points[i+4] * (1 + depth / 122) * (layer === 0 ? 0.84 : 1.12);
      const radius = points[i+5] * (layer === 0 ? 1.01 : 1.17);
      const r2 = radius * radius;
      const x0 = Math.floor(x - radius), x1 = Math.ceil(x + radius);
      const y0 = Math.floor(y - radius), y1 = Math.ceil(y + radius);
      if (x0 < 0 || y0 < 0 || x1 >= W || y1 >= H) continue;
      for (let row = y0; row <= y1; row++) {
        const dy = row - y;
        for (let col = x0; col <= x1; col++) {
          const dx = col - x;
          const f = 1 - (dx * dx + dy * dy) / r2;
          if (f <= 0) continue;
          const amount = intensity * f;
          const idx = (row * W + col) * 3;
          projected[idx] += amount * rgb[0];
          projected[idx+1] += amount * rgb[1];
          projected[idx+2] += amount * rgb[2];
        }
      }
    }
    const rgba = buffer.data;
    for (let i = 0, k = 0; i < projected.length; i += 3, k += 4) {
      const peak = Math.max(projected[i], projected[i+1], projected[i+2]);
      if (peak <= 0) { rgba[k+3] = 0; continue; }
      const opacity = 1 - Math.exp(-peak / 174);
      const factor = 238 / Math.max(peak, 1);
      for (let c = 0; c < 3; c++) {
        const t = projected[i+c] * factor;
        rgba[k+c] = light ? 255 - t : t + Math.min(95, Math.max(0, (peak - 350) * 0.18));
      }
      rgba[k+3] = Math.floor(opacity * 255);
    }
    context.putImageData(buffer, 0, 0);
  }
  let queued = false;
  function schedule() {
    if (queued) return;
    queued = true;
    requestAnimationFrame(() => { project(); queued = false; });
  }
  function reset() { [yaw, pitch, roll] = initial; schedule(); }
  let drag = null;
  cloud.addEventListener("pointerdown", (event) => {
    if (!event.isPrimary) return;
    cloud.setPointerCapture(event.pointerId);
    drag = {x:event.clientX, y:event.clientY, yaw, pitch};
  });
  cloud.addEventListener("pointermove", (event) => {
    if (!drag || !event.isPrimary) return;
    yaw = drag.yaw - 4.9 * (event.clientX - drag.x) / cloud.clientWidth;
    pitch = drag.pitch + 3.5 * (event.clientY - drag.y) / cloud.clientHeight;
    schedule();
  });
  cloud.addEventListener("lostpointercapture", () => { drag = null; });
  cloud.addEventListener("keydown", (event) => {
    const changes = {ArrowLeft:[0.14,0],ArrowRight:[-0.14,0],ArrowUp:[0,-0.14],ArrowDown:[0,0.14]};
    if (event.key === "Home") { reset(); event.preventDefault(); return; }
    if (!Object.hasOwn(changes, event.key)) return;
    const pair = changes[event.key];
    yaw += pair[0]; pitch += pair[1];
    event.preventDefault(); schedule();
  });
  $("reset").onclick = reset;
  cloud.addEventListener("dblclick", reset);
  document.addEventListener("themechange", schedule);
  project();
})();
