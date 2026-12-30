// Draw the reader's local point connections and timed visibility events.
(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const stage=$("flow"), screen=$("flow-screen"), ctx=screen.getContext("2d");
  const map=$("path-locator-map"), mctx=map.getContext("2d");
  const keys=window.L2B_FLOW.days.map(day=>day*10);
  const palette=["#80c5ff","#5afcd8","#ff9885"];
  let field="wall", tails=true, pick=null, hits=[], queued=0, ready=false, state=null;
  const {tables,point}=window.L2B_LINEAGE;
  const plate=screen.parentElement;
  plate.insertAdjacentHTML("beforeend",`
    <div class="path-heading path-overview">
      <strong>Whole section</strong><span>Cell annotations</span>
    </div>
    <div class="path-heading path-zoom">
      <strong id="path-region"></strong><span>Cell paths <i id="path-scale"></i></span>
    </div>
    <svg class="path-link" aria-hidden="true">
      <path id="path-beam"/><path id="path-rails"/>
      <rect id="path-focus"/><path id="path-corners"/>
    </svg>`);
  const zoomTitle=plate.querySelector(".path-zoom");
  $("path-record").setAttribute("aria-live","polite");
  zoomTitle.append($("path-record"));
  map.setAttribute("aria-label","Axolotl forebrain section colored by cell annotation. The outlined window matches the enlarged cell paths.");

  // All screen coordinates below are CSS pixels, independent of device resolution.
  function layout({w,h,d}){
    const box=map.getBoundingClientRect(), origin=plate.getBoundingClientRect(), detail=screen.getBoundingClientRect();
    const width=Math.round(box.width*d),height=Math.round(box.height*d);
    if(map.width!==width||map.height!==height){map.width=width;map.height=height;}
    const scale=Math.min(box.width/1000,box.height/800);
    const side=Math.min(w,h)*.93;
    const left=detail.x-origin.x+(w-side)/2,top=detail.y-origin.y+(h-side)/2;
    const dx=box.width/2-500*scale,dy=box.height/2-400*scale;
    const x=box.x-origin.x+dx,y=box.y-origin.y+dy;
    const size=window.L2B_PATHS[field].width*scale;
    const stacked=box.bottom<=detail.top+1;
    $("path-scale").textContent=(side/size).toFixed(1)+"×";
    const focus=$("path-focus");
    focus.setAttribute("width",size);focus.setAttribute("height",size);
    return {scale,side,left,top,dx,dy,x,y,size,stacked,w,h,d};
  }
  function connector(view,j,t){
    const {scale,left,top,x,y,size,stacked,side}=view;
    const reg=window.L2B_PATHS[field],r=(t-keys[j])/(keys[j+1]-keys[j]);
    const cx=reg.centers[j][0]*(1-r)+reg.centers[j+1][0]*r;
    const u=x+scale*cx-size/2,v=y+scale*reg.centers[j][1]-size/2;
    $("path-focus").setAttribute("x",u);$("path-focus").setAttribute("y",v);
    const pad=side*.032, a=left-pad,b=top-pad,length=side+pad*2;
    const start=stacked?[u,v+size]:[u+size,v],end=[u+size,v+size];
    const near=[a,b],far=stacked?[a+length,b]:[a,b+length];
    $("path-rails").setAttribute("d",`M${start}L${near}M${end}L${far}`);
    $("path-beam").setAttribute("d",`M${start}L${near}L${far}L${end}Z`);
    const arm=Math.min(9,size*.33);
    $("path-corners").setAttribute("d",[[u,v,1,1],[u+size,v,-1,1],[u,v+size,1,-1],[u+size,v+size,-1,-1]]
      .map(([px,py,sx,sy])=>"M"+(px+sx*arm)+" "+py+"H"+px+"v"+sy*arm).join(""));
  }
  function overview(view,g,prev,r){
    const {scale,dx,dy,d}=view;
    mctx.setTransform(d,0,0,d,0,0);
    mctx.clearRect(0,0,map.width/d,map.height/d);
    const rad=Math.max(.66,scale*2.12);
    for(const [k,ids] of g.classes[0].entries()){
      mctx.fillStyle=window.L2B_FLOW.palette[k];
      for(let a=0;a<ids.length;a+=300){
        mctx.beginPath();
        for(let b=a;b<Math.min(a+300,ids.length);b++){
          const i=ids[b],q=prev&&prev.radius[i]?1-r:0;
          const x=dx+scale*(g.u[i]+(q?(prev.u[i]-g.u[i])*q:0));
          const y=dy+scale*(g.v[i]+(q?(prev.v[i]-g.v[i])*q:0));
          const radius=rad*g.radius[i];
          mctx.moveTo(x+radius,y);mctx.arc(x,y,radius,0,2*Math.PI);
        }
        mctx.fill();
      }
    }
  }
  function frame(t,view,gLayer,prev=null,r=1){
    if(field==="whole")return;
    const {w,h,d,side}=view;
    const j=t===200?3:keys.findIndex(k=>k>t)-1;
    const g=tables[field][j];
    const scale=side/1000;
    const x=(w-side)/2,y=(h-side)/2;
    const tr=(v,i)=> (i===0?x:y)+v*scale;
    const loop=(a,b,r)=>{ctx.beginPath();ctx.arc(a,b,r,0,Math.PI*2);};
    ctx.setTransform(d,0,0,d,0,0);ctx.globalAlpha=1;ctx.clearRect(0,0,w,h);
    ctx.strokeStyle="#53818d";ctx.lineWidth=1;ctx.beginPath();
    const pad=side*.032;
    ctx.roundRect(x-pad,y-pad,side+2*pad,side+2*pad,Math.min(12,pad));ctx.stroke();
    ctx.fillStyle="#081a2d";ctx.fill();
    for(let k=0;k<=10;k++)for(let n=0;n<=10;n++){
      ctx.fillStyle="#345471";ctx.fillRect(x+k*side/10-.56,y+n*side/10-.56,1.12,1.12);
    }
    hits=[];
    for(const e of g){
      const loc=point(e,t);if(!loc||loc[2]<=0)continue;
      const a=tr(loc[0],0),b=tr(loc[1],1),base=field==="rim"?12.2:14.7;
      const r=Math.max(3.35,base*scale)*Math.sqrt(loc[2]);
      const chosen=pick===e.id;
      const color=palette[e.type];
      hits.push({e,a,b,r});
      if(tails||chosen){
        ctx.lineCap="round";ctx.strokeStyle=color;ctx.lineWidth=chosen?2.2:1.35;
        const from=chosen?e.begin:Math.max(e.begin,t-20),end=chosen?e.end:t;
        let prev=point(e,from);
        for(let n=1;n<=13;n++){
          const pt=point(e,Math.min(end,from+(end-from)*n/13));
          ctx.globalAlpha=chosen ? .82:.10+.052*n;
          ctx.beginPath();ctx.moveTo(tr(prev[0],0),tr(prev[1],1));ctx.lineTo(tr(pt[0],0),tr(pt[1],1));ctx.stroke();
          prev=pt;
        }
        ctx.globalAlpha=1;
      }
      if(e.parent&&t-e.t<10){
        const elapsed=t-e.t,[mx,my]=point(e.parent,t),px=tr(mx,0),py=tr(my,1);
        const k=1-elapsed/10;
        ctx.strokeStyle=color;ctx.lineCap="round";ctx.globalAlpha=.68*k;
        ctx.lineWidth=1+Math.max(3,scale*8)*k;
        ctx.beginPath();ctx.moveTo(px,py);ctx.lineTo(a,b);ctx.stroke();
        if(elapsed<6){
          ctx.globalAlpha=.75*(1-elapsed/6);ctx.lineWidth=1.3;
          loop(px,py,Math.max(3.35,base*scale)*(1.3+.23*elapsed));ctx.stroke();
        }
        ctx.globalAlpha=1;
      }
      if(e.type===2&&Math.abs(e.t-t)<5){
        const dt=Math.abs(e.t-t);
        ctx.strokeStyle=color;ctx.globalAlpha=.74-dt*.14;
        ctx.lineWidth=1.45;loop(a,b,r*(1.5+dt*.34));ctx.stroke();ctx.globalAlpha=1;
      }
      const fill=ctx.createRadialGradient(a-r*.15,b-r*.2,.1,a,b,r*2.4);
      for(const [stop,value] of [[0,"#fff"],[.16,color],[.25,color+"d1"],[.325,color+"4f"],[.393,color+"e0"],[.47,color+"2b"],[1,color+"00"]])fill.addColorStop(stop,value);
      ctx.fillStyle=fill;ctx.fillRect(a-r*2.5,b-r*2.5,5*r,5*r);
      if(chosen){loop(a,b,r+5);ctx.strokeStyle="#fff";ctx.lineWidth=1.5;ctx.stroke();}
    }
    overview(view,gLayer,prev,r);
    connector(view,j,t);
    const rec=hits.find(p=>p.e.id===pick);
    $("path-record").hidden=!rec;
    if(rec){
      const {u,v,id}=rec.e;
      $("path-number").textContent="Path "+String(id).padStart(3,"0");
      $("path-pair").textContent=(u?u[3]:"Branch "+String(rec.e.parent.id).padStart(3,"0"))+" → "+(v?v[3]:"Exit");
    }
  }
  const draw=(tick,geom,parts,running=false)=>{
    cancelAnimationFrame(queued);queued=0;
    const prev=state,view=layout(geom),layer=parts[0].g;
    const fixed=keys.includes(tick);
    if(fixed)$("flow-caption").textContent=window.L2B_PATHS[field].points[tick/10].length+" cells in view";
    $("flow-origin").textContent=fixed?"Measured section":"LLM paths";
    // The section renderer reuses arrays. Hold just one snapshot to ease the
    // two views together. At a measured day, switch to its exact sample order.
    state={tick,geom,parts,view,u:layer.u.slice(),v:layer.v.slice(),radius:layer.radius.slice()};
    const animate=running&&!fixed&&prev&&prev.tick+1===tick;
    if(animate){
      const start=performance.now(), span=100/Number($("flow-speed").value);
      const tween=now=>{
        if(field==="whole")return;
        const r=Math.max(0,Math.min(1,(now-start)/span));
        frame(prev.tick+r,view,layer,prev,r);
        queued=r<1?requestAnimationFrame(tween):0;
      };
      queued=requestAnimationFrame(tween);
    } else frame(tick,view,layer);
  };
  function settle(){
    if(!queued||!state)return;
    cancelAnimationFrame(queued);queued=0;
    frame(state.tick,state.view,state.parts[0].g);
  }
  function pickPoint(event){
    const rect=screen.getBoundingClientRect();
    let best=24, id=null;
    for(const h of hits){
      const d=Math.hypot(h.a-event.clientX+rect.x,h.b-event.clientY+rect.y);
      if(d<best){best=d;id=h.e.id;}
    }
    pick=pick===id?null:id;
  }
  window.L2B_DETAIL={draw,pick:pickPoint,settle};
  screen.addEventListener("keydown",e=>{
    if(!state||!hits.length||!["ArrowDown","ArrowUp","Escape"].includes(e.key))return;
    e.preventDefault();
    if(e.key==="Escape")pick=null;
    else{
      const index=hits.findIndex(h=>h.e.id===pick);
      const next=e.key==="ArrowDown"?index+1:(index<0?hits.length-1:index-1);
      pick=hits[(next+hits.length)%hits.length].e.id;
      if($("flow-play").getAttribute("aria-label")==="Pause")$("flow-play").click();
    }
    draw(state.tick,state.geom,state.parts);
  });
  function mode(value){
    field=value;pick=null;state=null;cancelAnimationFrame(queued);
    const detail=field!=="whole";
    const guide=$("motion-guide") || document.querySelector("#motion .motion-copy");
    if(guide)guide.textContent=detail
      ? "Follow the highlighted region of the axolotl forebrain. Select a cell in the enlarged view to inspect its path."
      : "Move the lens over the section or tap to pin it. Switch between cell types, density and marker signals.";
    $("path-region").textContent=field==="rim"?"Outer rim":"Medial wall";
    for(const b of document.querySelectorAll("[data-field]"))b.setAttribute("aria-pressed",b.dataset.field===value);
    document.querySelectorAll(".field-download").forEach(a=>a.hidden=detail);
    document.querySelectorAll(".paths-download").forEach(a=>a.hidden=!detail);
    $("path-output").href="https://github.com/Code2Bioinformatics/LLM2Bio/tree/main/pipelines/dynamics/"+(detail?"paths":"fields");
    $("flow-screen").setAttribute("aria-label",detail?"Click a dot or use the up and down arrows to inspect a path. Use left and right arrows to step or space to play.":"Whole section. Select a location for 3× detail. Use arrow keys to step or space to play.");
    stage.dispatchEvent(new CustomEvent("cell-view",{detail}));
  }
  for(const b of document.querySelectorAll("[data-field]"))b.onclick=()=>mode(b.dataset.field);
  $("toggle-tails").onclick=()=>{
    tails=!tails;$("toggle-tails").setAttribute("aria-pressed",tails);
    if(state)draw(state.tick,state.geom,state.parts);
  };
  $("path-expand").onclick=()=>$("flow-expand").click();
  new MutationObserver(()=>{
    $("path-expand").setAttribute("aria-label",$("flow-expand").title);
    $("path-expand").title=$("flow-expand").title;
    $("path-expand").querySelector("path").setAttribute("d",$("flow-expand").querySelector("path").getAttribute("d"));
  }).observe($("flow-expand"),{attributes:true,attributeFilter:["title"]});
  for(const link of document.querySelectorAll(".paper-sequence a"))link.addEventListener("click",()=>mode("whole"));
  for(const link of document.querySelectorAll('a[href="#motion"]:not(.paper-sequence a)')){
    link.addEventListener("click",()=>{mode("wall");stage.dispatchEvent(new Event("run-cells"));});
  }
  function start(){
    const code=location.hash.slice(1);
    if(["rim","wall","whole","paths"].includes(code)){
      mode(code==="paths"?"wall":code);
      requestAnimationFrame(()=>$("motion").scrollIntoView());
    }else if(!ready)mode("wall");
    ready=true;
  }
  start();window.addEventListener("hashchange",start);
})();
