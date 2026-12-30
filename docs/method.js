(() => {
  "use strict";
  // Each row contains display x, y, the map-assisted reading, then the held-out annotation.
  // Coordinates are in the original 0–1000 format. WM denotes white matter.
  const spots = [[661, 942, "L4", "L4"], [855, 457, "L1", "L1"], [174, 867, "WM", "WM"], [45, 743, "L6", "L6"], [625, 780, "L3", "L3"], [704, 270, "L2", "L2"], [260, 693, "L5", "L5"], [411, 406, "L2", "L2"], [310, 955, "L6", "WM"], [102, 543, "L4", "L4"], [303, 818, "L5", "L5"], [826, 58, "L3", "L3"], [117, 668, "L5", "L5"], [425, 730, "L4", "L4"]];
  const byId = id => document.getElementById(id);
  const map = byId("route-map");
  let current = 0;
  const code = i => String(i + 1).padStart(2, "0");
  const label = value => value === "WM" ? "White matter" : value;
  const targets = spots.map(([x, y], i) => {
    const button = document.createElement("button");
    button.type = "button";
    button.setAttribute("aria-label", "Inspect spot " + code(i));
    button.title = "Spot " + code(i);
    button.style.left = x / 10 + "%";
    button.style.top = y / 10 + "%";
    button.onclick = () => select(i);
    button.onkeydown = event => {
      const steps = {ArrowLeft:-1, ArrowUp:-1, ArrowRight:1, ArrowDown:1};
      if (!(event.key in steps)) return;
      event.preventDefault();
      select(i + steps[event.key]);
      targets[current].focus({preventScroll:true});
    };
    map.append(button);
    return button;
  });
  function select(next) {
    current = (next + spots.length) % spots.length;
    targets.forEach((target, i) => {
      target.setAttribute("aria-pressed", String(i === current));
      target.tabIndex = i === current ? 0 : -1;
    });
    const [, , answer, reference] = spots[current];
    byId("route-index").textContent = "Spot " + code(current) + " / " + spots.length;
    byId("route-output").textContent = answer;
    byId("route-answer").textContent = label(answer);
    byId("route-key").textContent = label(reference);
    const row = document.querySelector(".route-direct");
    row.classList.remove("route-active");
    void row.offsetWidth;
    row.classList.add("route-active");
  }
  byId("route-prev").onclick = () => select(current - 1);
  byId("route-next").onclick = () => select(current + 1);
  byId("route-study").addEventListener("click", () => document.querySelector('[data-wf="t14"]').click());
  select(0);
})();
