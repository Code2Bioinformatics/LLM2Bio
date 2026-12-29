document.querySelectorAll(".paper-sequence a").forEach((link,i) => {
  link.addEventListener("click", () => document.querySelectorAll("#daystrip button")[i]?.click());
});
(() => {
  "use strict";
  const stack = document.querySelector(".folio-specimen");
  if (!stack) return;
  const layers = [...stack.querySelectorAll(".folio-plane")];
  const keys = [...stack.querySelectorAll(".folio-keys button")];
  const detail = stack.querySelector(".folio-detail");
  const summary = detail.textContent;
  const reset = stack.querySelector(".folio-all");
  const control = stack.querySelector(".folio-pause");
  const reduce = matchMedia("(prefers-reduced-motion: reduce)");
  let active = -1;
  function pause(value) {
    stack.classList.toggle("is-still", value);
    control.setAttribute("aria-label", (value ? "Play" : "Pause") + " section animation");
    control.querySelector("path").setAttribute("d",value ? "M6 4.5 15 10l-9 5.5z" : "M7 5v10M13 5v10");
  }
  function highlight(index) {
    layers.forEach((layer,i) => layer.classList.toggle("is-muted", index >= 0 && index !== i));
  }
  function select(index) {
    highlight(-1);
    active = index;
    const single = index >= 0;
    stack.classList.toggle("is-single", single);
    keys.forEach((key,i) => {
      key.setAttribute("aria-pressed", String(i === index));
      layers[i].classList.toggle("is-selected", i === index);
    });
    detail.textContent = single ? keys[index].dataset.cells + " cells" : summary;
    reset.hidden = !single;
    control.hidden = single;
  }
  keys.forEach((key,i) => {
    key.addEventListener("click", () => select(i === active ? -1 : i));
    key.addEventListener("pointerenter", event => {
      if (event.pointerType === "mouse" && active < 0) highlight(i);
    });
    key.addEventListener("pointerleave", () => highlight(-1));
    key.addEventListener("focus", () => { if (key.matches(":focus-visible")) highlight(i); });
    key.addEventListener("blur", () => highlight(-1));
  });
  function showAll() {
    if (active < 0) return;
    keys[active].focus({preventScroll:true});
    select(-1);
  }
  reset.addEventListener("click", showAll);
  stack.addEventListener("keydown", event => { if (event.key === "Escape") showAll(); });
  control.addEventListener("click", () => pause(!stack.classList.contains("is-still")));
  pause(reduce.matches);
  reduce.addEventListener("change", () => pause(reduce.matches));
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(([entry]) => stack.classList.toggle("out-of-view", !entry.isIntersecting)).observe(stack);
  }
})();
