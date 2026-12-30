/* Additional controls for the existing task viewer. The gallery remains the
   only owner of plate selection, captions, keyboard navigation and sources. */
(() => {
  "use strict";
  const byId = id => document.getElementById(id);
  const dialog = byId("viewer"), image = byId("view-img");
  if (!dialog || !image || byId("view-tour")) return;
  const figure = byId("view-figure"), title = byId("view-name");
  const close = byId("view-close"), next = byId("view-next"), prev = byId("view-prev");
  const count = byId("current-view"), controls = dialog.querySelector(".view-controls");
  let total = 0;
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const dwell = 6000;
  const icons = {
    play: '<path d="M7 4.5 19 12 7 19.5Z" fill="currentColor" stroke-width="1"/>',
    pause: '<path d="M8.5 5v14m7-14v14" stroke-width="3"/>',
    zoom: '<circle cx="10.3" cy="10.3" r="6.7"/><path d="m15 15 5.4 5.4M7.5 10.3h5.6M10.3 7.5v5.6"/>',
    reset: '<path d="M4 9V4h5m6 0h5v5M4 15v5h5m6 0h5v-5"/>',
    save: '<path d="M12 3v11m-4.5-4 4.5 4.5 4.5-4.5M4 15v5h16v-5"/>'
  };
  function element(tag, id, cls) {
    const e = document.createElement(tag);
    if (id) e.id = id;
    if (cls) e.className = cls;
    if (tag === "button") e.type = "button";
    return e;
  }
  function label(el, icon, text) {
    el.innerHTML = '<svg aria-hidden="true" viewBox="0 0 24 24">'+icons[icon]+'</svg><span>'+text+'</span>';
  }
  const save = element("a","view-save","plate-action");
  save.setAttribute("aria-label","Download figure");
  label(save,"save","Download");
  close.autofocus = true;
  close.before(save);
  const nav = element("div",null,"plate-nav");
  nav.append(prev,count,next);
  const play = element("button","view-tour","plate-action");
  const zoom = element("button","view-zoom","plate-action");
  const meter = element("div",null,"plate-progress");
  meter.setAttribute("aria-hidden","true");
  let ticks = [];
  controls.append(meter,play,nav,zoom);
  const pane = element("button","view-pane");
  image.before(pane); pane.append(image);
  image.draggable = false;
  const guide = element("span","view-guide","sr-only");
  guide.textContent = "Select the illustration to zoom. Drag or use Shift with arrow keys to pan. Press 0 to reset. Left and right arrows change tasks.";
  pane.setAttribute("aria-describedby",guide.id);
  pane.setAttribute("aria-keyshortcuts","0 Shift+ArrowLeft Shift+ArrowRight Shift+ArrowUp Shift+ArrowDown");
  const status = element("span","view-status","sr-only");
  status.setAttribute("role","status");
  dialog.append(guide,status);
  dialog.classList.add("plate-ready");

  let playing=false, advancing=false, visited=0, timer, fade;
  let source="", number=0, generation=0, loaded=false;
  function clearTimer() {
    clearTimeout(timer); clearTimeout(fade);
    dialog.classList.remove("plate-leaving");
    meter.querySelector(".timed")?.classList.remove("timed");
  }
  function tour(enabled) {
    playing = enabled;
    visited = 1;
    clearTimer();
    label(play,enabled?"pause":"play",enabled?"Pause tour":"Play tour");
    play.title = enabled ? "Pause on this illustration" : "Show all "+total+" figures in this collection";
    if (playing) {
      reset();
      figure.scrollTop=0;
      schedule();
    }
  }
  function schedule() {
    clearTimer();
    if (!playing || !dialog.open || !loaded || document.hidden) return;
    if (!motion.matches) {
      const tick=ticks[number-1];
      // Restart the timing mark even when pausing and resuming one plate.
      void tick.offsetWidth;
      tick.classList.add("timed");
      if (visited < total) fade=setTimeout(()=>dialog.classList.add("plate-leaving"),dwell-180);
    }
    timer=setTimeout(()=>{
      if (!dialog.open || document.hidden || !playing || visited>=total) { tour(false); return; }
      visited++;
      advancing=true;
      next.click();
    },dwell);
  }
  function stop() { if (playing) tour(false); }
  meter.style.setProperty("--plate-dwell", dwell+"ms");
  play.addEventListener("click",()=>tour(!playing));
  save.addEventListener("click",e=>{if(!loaded)e.preventDefault();stop()});
  dialog.querySelector(".vlinks").addEventListener("click",stop);
  document.addEventListener("visibilitychange",()=>{if(document.hidden)stop()});
  window.addEventListener("pagehide",stop);
  motion.addEventListener("change",stop);
  tour(false);

  // Translate the original raster inside an exactly 3:2 clipping region.
  let scale=1, x=0, y=0, oldWidth=0;
  let gesture, ignoreClick=false;
  const pointers=new Map();
  const limit=(v,r)=>Math.max(-r,Math.min(r,v));
  function transform(s,dx,dy) {
    const before=scale>1;
    scale=Math.min(4,Math.max(1,s));
    x=limit(dx,(scale-1)*pane.clientWidth/2);
    y=limit(dy,(scale-1)*pane.clientHeight/2);
    image.style.transform=scale===1?"none":"translate("+x+"px,"+y+"px) scale("+scale+")";
    const enlarged=scale>1;
    if(before===enlarged && zoom.firstChild) return;
    pane.classList.toggle("magnified",enlarged);
    label(zoom,enlarged?"reset":"zoom",enlarged?"Reset zoom":"Zoom in");
    zoom.setAttribute("aria-label",enlarged?"Reset zoom":"Zoom in");
    zoom.title=enlarged?"Reset zoom (0)":"Zoom into the illustration (+)";
    pane.setAttribute("aria-label",enlarged?"Reset illustration zoom":"Zoom into the illustration");
  }
  function reset() {
    gesture=null; pointers.clear();
    pane.classList.remove("dragging");
    transform(1,0,0);
  }
  function toggle(px=0,py=0) {
    stop();
    if (scale>1) {reset();return}
    const s=pane.clientWidth<510?3:2;
    transform(s,px*(1-s),py*(1-s));
  }
  zoom.addEventListener("click",()=>toggle());
  pane.addEventListener("click",e=>{
    if (ignoreClick && e.detail>0) {ignoreClick=false;return}
    const r=pane.getBoundingClientRect();
    if (!e.detail) toggle();
    else toggle(e.clientX-r.left-r.width/2,e.clientY-r.top-r.height/2);
  });
  new ResizeObserver(()=>{
    if (!pane.clientWidth) return;
    const ratio=oldWidth?pane.clientWidth/oldWidth:1;
    oldWidth=pane.clientWidth;
    if(scale>1) transform(scale,x*ratio,y*ratio);
  }).observe(pane);
  function point(e) {
    const rect=pane.getBoundingClientRect();
    return {x:e.clientX-rect.left-rect.width/2,y:e.clientY-rect.top-rect.height/2};
  }
  function center() {
    const [a,b]=pointers.values();
    return b?{x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.max(1,Math.hypot(a.x-b.x,a.y-b.y))}:a;
  }
  function begin() {
    gesture={p:center(),s:scale,x,y};
  }
  pane.addEventListener("pointerdown",e=>{
    if (e.button!==0 || pointers.size>=2) return;
    stop();
    if(!pointers.size) ignoreClick=false;
    pointers.set(e.pointerId,point(e));
    pane.setPointerCapture(e.pointerId);
    if(pointers.size===2) ignoreClick=true;
    begin();
  });
  pane.addEventListener("pointermove",e=>{
    if (!pointers.has(e.pointerId)) return;
    pointers.set(e.pointerId,point(e));
    const p=center(), start=gesture.p;
    if (Math.hypot(p.x-start.x,p.y-start.y)>5) ignoreClick=true;
    if (!ignoreClick || (!p.d && scale===1)) return;
    pane.classList.add("dragging");
    const s=p.d?Math.max(1,Math.min(4,gesture.s*p.d/start.d)):gesture.s;
    transform(s,p.x-(start.x-gesture.x)*s/gesture.s,p.y-(start.y-gesture.y)*s/gesture.s);
  });
  function end(e) {
    if (!pointers.delete(e.pointerId)) return;
    if (pointers.size) {begin();return}
    pane.classList.remove("dragging");
    const p=point(e), dx=p.x-gesture.p.x, dy=p.y-gesture.p.y;
    const swipe=e.type==="pointerup" && e.pointerType!=="mouse" && gesture.s===1 && scale===1 &&
      Math.abs(dx)>Math.max(34,pane.clientWidth*.09) && Math.abs(dx)>Math.abs(dy)*1.4;
    gesture=null;
    if (swipe) {ignoreClick=true;(dx<0?next:prev).click()}
    else if (scale<1.04) transform(1,0,0);
  }
  for (const type of ["pointerup","pointercancel","lostpointercapture"])pane.addEventListener(type,end);
  dialog.addEventListener("keydown",e=>{
    if (e.ctrlKey || e.altKey || e.metaKey || !dialog.open) return;
    const moves={ArrowLeft:[1,0],ArrowRight:[-1,0],ArrowUp:[0,1],ArrowDown:[0,-1]};
    if (scale>1 && e.shiftKey && Object.hasOwn(moves,e.key)) {
      const [a,b]=moves[e.key];
      e.preventDefault(); e.stopPropagation();
      transform(scale,x+a*pane.clientWidth*.13,y+b*pane.clientHeight*.13);
    } else if (["0","-","+","="].includes(e.key)) {
      e.preventDefault();stop();
      if(e.key==="0")reset();
      else {
        const s=Math.max(1,Math.min(4,scale*(e.key==="-"?1/1.5:1.5)));
        transform(s,x*s/scale,y*s/scale);
      }
    }
  },true);
  reset();

  // Existing gallery.js updates the same img on every navigation method.
  // Wait for decode so a fast sequence cannot offer the previous download.
  function sync() {
    if (!dialog.open) {
      generation++; source=""; loaded=false; advancing=false;
      tour(false);reset();status.textContent="";
      save.removeAttribute("href"); save.removeAttribute("download");
      return;
    }
    if (source===image.src) return;
    const token=++generation;
    source=image.src;
    const automatic=advancing;
    advancing=false; loaded=false;
    if(!automatic)stop();
    figure.scrollTop=0;
    pane.classList.add("changing");
    reset();
    number=Number.parseInt(count.textContent,10);
    const code=dialog.dataset.code.toUpperCase();
    if (total !== Number(dialog.dataset.count)) {
      total = Number(dialog.dataset.count);
      ticks = Array.from({length:total},()=>element("i"));
      meter.replaceChildren(...ticks);
      play.title="Show all "+total+" figures in this collection";
    }
    for(const [i,tick] of ticks.entries()) {
      tick.classList.toggle("past",i<number-1);
      tick.classList.toggle("here",i===number-1);
      tick.classList.remove("timed");
    }
    // Retaining a real href preserves focus when an arrow is pressed after downloading.
    save.href=image.src;
    save.setAttribute("aria-disabled","true");
    save.download="LLM2Bio-"+code+".webp";
    const description=code+", "+title.textContent+", figure "+number+" of "+total;
    if(!automatic)status.textContent=description;
    const ready=()=>{
      if(token!==generation || !dialog.open || image.src!==source) return;
      loaded=true;
      const size=image.naturalWidth+" × "+image.naturalHeight;
      save.href=image.currentSrc || image.src;
      save.title="Download "+code+" · WebP · "+size;
      save.setAttribute("aria-label",save.title);
      save.removeAttribute("aria-disabled");
      pane.classList.remove("changing");
      schedule();
    };
    image.decode().then(ready,()=>{
      if (token!==generation) return;
      if(image.complete && image.naturalWidth)ready();
      else {
        tour(false);
        pane.classList.remove("changing");
        status.textContent="This illustration could not be loaded.";
      }
    });
  }
  const observer=new MutationObserver(sync);
  observer.observe(dialog,{attributes:true,attributeFilter:["open"]});
  observer.observe(image,{attributes:true,attributeFilter:["src"]});
  if (dialog.open)sync();
})();
