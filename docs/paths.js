// Draw the reader's local point connections and timed visibility events.
(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const stage=$("flow"), screen=$("flow-screen"), ctx=screen.getContext("2d");
  const mini=$("path-locator-map"), mctx=mini.getContext("2d");
  const keys=[20,50,100,150,200];
  const palette=["#80c5ff","#5afcd8","#ff9885"];
  let field="wall", tails=true, pick=null, hits=[], queued=0, ready=false, state=null;
  const {tables,point}=window.L2B_LINEAGE;
  function locator(parts,j,t){
    if(mini.offsetWidth===0)return;
    mctx.clearRect(0,0,480,384);
    for(const {g,alpha} of parts){
      mctx.globalAlpha=alpha;
      for(const [k,ids] of g.classes[0].entries()){
        mctx.fillStyle=window.L2B_FLOW.palette[k];
        for(const i of ids){const s=g.radius[i]*2.1;mctx.fillRect(8+g.u[i]*.463,6+g.v[i]*.463,s,s);}
      }
    }
    const reg=window.L2B_PATHS[field],r=(t-keys[j])/(keys[j+1]-keys[j]);
    const x=reg.centers[j][0]*(1-r)+reg.centers[j+1][0]*r;
    const y=reg.centers[j][1],side=reg.width*.463;
    mctx.globalAlpha=1;
    mctx.lineWidth=7;mctx.strokeStyle="#081624";
    mctx.strokeRect(8+.463*x-side/2,6+.463*y-side/2,side,side);
    mctx.lineWidth=3.5;mctx.strokeStyle="#fff6cf";
    mctx.strokeRect(8+.463*x-side/2,6+.463*y-side/2,side,side);
  }
  function frame(t,geom,parts){
    if(field==="whole")return;
    const {w,h,d}=geom;
    const j=t===200?3:keys.findIndex(k=>k>t)-1;
    const src=window.L2B_PATHS[field], g=tables[field][j];
    const sm=w<700&&h>w*.49;
    const side=Math.min(h*.902,w*(sm ? .912:.500)),scale=side/1000;
    const x=(w-side)/2,y=(h-side)/2;
    const tr=(v,i)=> (i===0?x:y)+v*scale;
    const loop=(a,b,r)=>{ctx.beginPath();ctx.arc(a,b,r,0,Math.PI*2);};
    ctx.setTransform(d,0,0,d,0,0);ctx.globalAlpha=1;ctx.clearRect(0,0,w,h);
    ctx.strokeStyle="#224364";ctx.lineWidth=1;ctx.beginPath();
    const pad=side*.032;
    ctx.roundRect(x-pad,y-pad,side+2*pad,side+2*pad,14);ctx.stroke();
    ctx.fillStyle="#071729";ctx.fill();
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
    locator(parts,j,t);
    const day=keys.indexOf(t);
    $("flow-caption").textContent=day!==-1?src.points[keys[day]/10].length+" cells":"Days "+keys[j]/10+" to "+keys[j+1]/10;
    $("flow-origin").textContent=day!==-1?"Measured section":"LLM paths";
    const rec=hits.find(p=>p.e.id===pick);
    $("path-record").hidden=!rec;
    if(rec){
      const {u,v,id}=rec.e;
      $("path-number").textContent="Path "+String(id).padStart(3,"0");
      $("path-pair").textContent=(u?u[3]:"Branch "+String(rec.e.parent.id).padStart(3,"0"))+" → "+(v?v[3]:"Exit");
    }
  }
  const draw=(tick,geom,parts)=>{
    cancelAnimationFrame(queued);
    const prev=state;state={tick,geom,parts};
    const animate=prev&&prev.tick+1===tick&&$("flow-play").getAttribute("aria-label")==="Pause"&&field!=="whole";
    if(animate){
      const start=performance.now(), span=100/Number($("flow-speed").value);
      const tween=now=>{
        if(field==="whole")return;
        const r=Math.max(0,Math.min(1,(now-start)/span));
        frame(prev.tick+r,geom,parts);
        if(r<1)queued=requestAnimationFrame(tween);
      };
      queued=requestAnimationFrame(tween);
    } else frame(tick,geom,parts);
  };
  function pickPoint(event){
    const rect=screen.getBoundingClientRect();
    let best=24, id=null;
    for(const h of hits){
      const d=Math.hypot(h.a-event.clientX+rect.x,h.b-event.clientY+rect.y);
      if(d<best){best=d;id=h.e.id;}
    }
    pick=pick===id?null:id;
  }
  window.L2B_DETAIL={draw,pick:pickPoint};
  function mode(value){
    field=value;pick=null;state=null;cancelAnimationFrame(queued);
    const detail=field!=="whole";
    for(const b of document.querySelectorAll("[data-field]"))b.setAttribute("aria-pressed",b.dataset.field===value);
    document.querySelectorAll(".field-download").forEach(a=>a.hidden=detail);
    document.querySelectorAll(".paths-download").forEach(a=>a.hidden=!detail);
    $("path-output").href="https://github.com/Code2Bioinformatics/LLM2Bio/tree/main/pipelines/dynamics/"+(detail?"paths":"fields");
    $("flow-screen").setAttribute("aria-label",detail?"Individual point paths. Click a dot to inspect its path. Use arrow keys to step or space to play.":"Whole section. Select a location for 3× detail. Use arrow keys to step or space to play.");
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
