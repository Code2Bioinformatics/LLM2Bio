// Render the literal 0.1-day responses. No time steps are inferred in this player.
(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const data = window.L2B_FLOW, stage=$("flow"), canvas=$("flow-screen"), inset=$("flow-micro");
  const context=canvas.getContext("2d"), lens=inset.getContext("2d");
  const reduced=matchMedia("(prefers-reduced-motion: reduce)");
  const ticks=data.days.map(day=>day*10), clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
  const channels=["Cell annotations","Cell density","Injury markers","Progenitor markers","Neuronal markers"];
  const notes=["","Density around each cell","ATF3 · TNC · S100A10","SOX2 · NES · SLC1A3","DCX · GAP43 · NPTX1"];
  const colors=["#32528a","#1680cb","#17b4e2","#1bd2d9","#4aefd1","#91f1bc","#d7ed8a","#ffcd71","#ffa064","#ff756c","#ffbacc","#fff2cf"];
  const groups=data.labels, guide=Array.from({length:12},(_,j)=>[[180,350,650,820][j%4],[170,400,630][Math.floor(j/4)]]);
  let tick=20, running=!reduced.matches, visible=false, timer, speed=1, selected=-1;
  let mode=0, magnify=!matchMedia("(max-width:760px)").matches, pinned=false, arrows=false;
  let local=false, focus=[705,210], parts=[], geom=null, lastPlot=null;
  const layers = data.samples.map(packed=>{
    const s=atob(packed), n=s.length/9;
    const x=new Float32Array(n),y=new Float32Array(n),w=new Float32Array(n*12);
    const codes=channels.map(()=>new Uint8Array(n));
    const classes=channels.map((_,m)=>Array.from({length:m?colors.length:groups.length},()=>[]));
    for(let i=0;i<n;i++){
      const c=k=>s.charCodeAt(i*9+k);
      x[i]=(c(0)+256*c(2))/10;
      y[i]=(c(1)+256*c(3))/10;
      classes[0][c(4)].push(i);
      for(let m=1;m<5;m++)classes[m][Math.min(colors.length-1,Math.floor(Math.sqrt(c(m+4)/255)*colors.length))].push(i);
      let sum=0;
      for(let k=0;k<12;k++){
        const v=Math.exp(-.5*(((x[i]-guide[k][0])/100)**2+((y[i]-guide[k][1])/135)**2));
        sum+=v;w[12*i+k]=v;
      }
      for(let k=0;k<12;k++)w[12*i+k]/=sum;
    }
    classes.forEach((ch,m)=>ch.forEach((list,k)=>{for(const i of list)codes[m][i]=k;}));
    const radius=new Float32Array(n).fill(1);
    return {x,y,w,n,classes,codes,u:x,v:y,radius};
  });
  function interval(t) {
    if(t===200)return 3;
    return ticks.findIndex(d=>d>t)-1;
  }
  const plans=window.L2B_WHOLE.map((rows,j)=>{
    const g=layers[j], h=layers[j+1], last=data.fields[j].at(-1);
    const rx=new Float64Array(g.n),ry=new Float64Array(g.n);
    for(let i=0;i<g.n;i++){
      const dest=rows[i][0];if(dest<0)continue;
      rx[i]=h.x[dest]-g.x[i];ry[i]=h.y[dest]-g.y[i];
      for(let k=0;k<12;k++){
        rx[i]-=g.w[12*i+k]*last[2+2*k]/10;
        ry[i]-=g.w[12*i+k]*last[3+2*k]/10;
      }
    }
    const layer={u:new Float64Array(2*g.n),v:new Float64Array(2*g.n),
      radius:new Float64Array(2*g.n),classes:g.classes.map(c=>c.map(()=>[]))};
    return {rows,rx,ry,layer};
  });
  function sample(){
    const a=interval(tick), field=data.fields[a], row=field[tick-ticks[a]];
    const fixed=ticks.indexOf(tick);
    if(fixed!==-1){parts=[{g:layers[fixed],alpha:1}];return row;}
    const {rows,rx,ry,layer}=plans[a],g=layers[a],h=layers[a+1],q=row[1]/1000;
    const {u,v,radius,classes}=layer;
    radius.fill(0);
    for(const c of classes)for(const list of c)list.length=0;
    for(let i=0;i<g.n;i++){
      const [dst,child,when]=rows[i];
      let x=g.x[i]+q*rx[i],y=g.y[i]+q*ry[i];
      for(let k=0;k<12;k++){
        x+=g.w[12*i+k]*row[2+2*k]/10;
        y+=g.w[12*i+k]*row[3+2*k]/10;
      }
      u[i]=x;v[i]=y;
      radius[i]=dst<0?Math.sqrt(clamp((when-tick)/4,0,1)):1;
      if(child>=0&&tick>=when){
        const r=(tick-when)/(ticks[a+1]-when);
        u[g.n+i]=x+r*(h.x[child]-h.x[dst]);v[g.n+i]=y+r*(h.y[child]-h.y[dst]);
        radius[g.n+i]=Math.sqrt(Math.min(1,(tick-when)/5));
      }
    }
    window.L2B_LINEAGE.project(layer,g.n,a,tick);
    for(let i=0;i<g.n;i++){
      const [dst,child,,change]=rows[i];
      const late=dst>=0&&tick>=change;
      for(let m=0;m<channels.length;m++){
        if(radius[i]>0)classes[m][late?h.codes[m][dst]:g.codes[m][i]].push(i);
        if(radius[g.n+i]>0)classes[m][h.codes[m][child]].push(g.n+i);
      }
    }
    parts=[{g:layer,alpha:1}];return row;
  }
  function size(el){
    const r=el.getBoundingClientRect(), d=Math.min(3,Math.max(1.65,devicePixelRatio),3480/Math.max(1,r.width));
    const w=Math.max(1,Math.round(r.width*d)),h=Math.max(1,Math.round(r.height*d));
    if(el.width!==w || el.height!==h){el.width=w;el.height=h;}
    return {w:r.width,h:r.height,d};
  }
  function dots(ctx,box,scale,center,zoom=1){
    const {w,h,d}=box,sz=scale*zoom;
    ctx.setTransform(d,0,0,d,0,0);
    ctx.clearRect(0,0,w,h);
    const radius=Math.max(.72,sz*1.86);
    const dx=w/2-center[0]*sz,dy=h/2-center[1]*sz;
    const ramp=mode?colors:data.palette;
    for(const {g,alpha} of parts){
      for(let c=0;c<ramp.length;c++){
        const on=mode||selected<0||c===selected;
        ctx.globalAlpha=alpha*(on?1:.085);
        ctx.fillStyle=ramp[c];
        const rad=radius*(!mode&&selected===c?1.22:1);
        const ids=g.classes[mode][c];
        for(let a=0;a<ids.length;a+=300){
          ctx.beginPath();
          for(let j=a;j<Math.min(a+300,ids.length);j++){
            const i=ids[j],x=dx+g.u[i]*sz,y=dy+g.v[i]*sz;
            if(x < -rad || y < -rad || x>w+rad || y>h+rad)continue;
            const r=rad*g.radius[i];ctx.moveTo(x+r,y);ctx.arc(x,y,r,0,Math.PI*2);
          }
          ctx.fill();
        }
      }
    }
    ctx.globalAlpha=1;
    return {dx,dy};
  }
  function drawArrow(x,y,u,v){
    const theta=Math.atan2(v-y,u-x);
    context.beginPath();context.moveTo(x,y);context.lineTo(u,v);
    for(const a of [theta-.52,theta+.52]){
      context.moveTo(u-6*Math.cos(a),v-6*Math.sin(a));context.lineTo(u,v);
    }
    context.stroke();
  }
  function draw(){
    if(!geom || !geom.w)return;
    if(local&&window.L2B_DETAIL){window.L2B_DETAIL.draw(tick,geom,parts,running);return;}
    const {w,h}=geom;
    const slim=w<700&&h>w*.49;
    const scale=Math.min(w*(slim ? .985 : .563)/1030,h/832);
    const {dx,dy}=dots(context,geom,scale,[500,400]);
    lastPlot={scale,dx,dy};
    if(arrows){
      const j=interval(tick), row=data.fields[j][tick-ticks[j]];
      context.save();context.strokeStyle="#fff9c7";context.fillStyle="#fff9c7";context.lineWidth=1.6;
      context.shadowColor="#040a18";context.shadowBlur=4;
      for(const [k,[a,b]] of guide.entries()){
        const x=dx+a*scale,y=dy+b*scale;
        context.beginPath();context.arc(x,y,2.4,0,Math.PI*2);context.fill();
        const u=row[2+2*k]*scale/10,v=row[3+2*k]*scale/10;
        if(Math.hypot(u,v)>3)drawArrow(x,y,x+u,y+v);
      }
      context.restore();
    }
    if(!magnify)return;
    const zoom=size(inset);
    if(zoom.w<=1)return;
    const cx=dx+focus[0]*scale,cy=dy+focus[1]*scale;
    const radius=zoom.w/6;
    dots(lens,zoom,scale,focus,3);
    const cRect=canvas.getBoundingClientRect(), lRect=inset.getBoundingClientRect();
    const x=lRect.x-cRect.x+zoom.w/2, y=lRect.y-cRect.y+zoom.h/2;
    const d=Math.hypot(x-cx,y-cy);
    context.strokeStyle=pinned?"#76fbde":"#d5f4ff";context.lineWidth=1.2;
    context.beginPath();context.arc(cx,cy,radius,0,Math.PI*2);context.stroke();
    if(d>radius+zoom.w*.5+6){
      const cos=(x-cx)/d,sin=(y-cy)/d;
      context.beginPath();context.moveTo(cx+radius*cos,cy+radius*sin);
      context.lineTo(x-(zoom.w*.5+4)*cos,y-(zoom.w*.5+4)*sin);
      context.strokeStyle="rgba(204,232,255,.46)";context.lineWidth=1;context.stroke();
    }
  }
  function updateKey(){
    const box=$("flow-key");box.replaceChildren();
    const title=document.createElement("div");title.textContent=mode?channels[mode]:"Highlight a group";box.append(title);
    if(mode){
      const bar=document.createElement("i");bar.className="ramp";
      bar.style.background="linear-gradient(to right,"+colors.join(",")+")";
      const label=document.createElement("p");label.textContent=notes[mode];
      const text=document.createElement("p");text.textContent="Low to high · 21-cell neighborhoods";
      box.append(label,bar,text);
    }else{
      for(const [i,name] of groups.entries()){
        const b=document.createElement("button");b.style.setProperty("--hue",data.palette[i]);
        b.append(document.createElement("i"),document.createTextNode(name));
        b.setAttribute("aria-pressed",selected===i);
        b.onclick=()=>{
          selected=selected===i?-1:i;
          box.querySelectorAll("button").forEach((el,j)=>el.setAttribute("aria-pressed",selected===j));
          draw();
        };
        box.append(b);
      }
    }
  }
  function render(){
    sample();
    const measured=ticks.includes(tick),j=interval(tick);
    stage.classList.toggle("measured",measured);
    $("flow-date").textContent=(tick/10).toFixed(1);
    $("flow-origin").textContent=measured?"Measured section":"LLM reconstruction";
    $("flow-caption").textContent=measured?layers[ticks.indexOf(tick)].n.toLocaleString("en-US")+" cells":"Days "+data.days[j]+" to "+data.days[j+1];
    $("flow-number").textContent=String(tick-19).padStart(3,"0")+" / 181";
    const range=$("flow-seek");
    range.value=tick;range.style.setProperty("--q",(tick-20)/1.8+"%");
    range.setAttribute("aria-valuetext","Day "+(tick/10).toFixed(1)+(measured?", measured":", estimated"));
    Array.from($("flow-marks").children).forEach((e,i)=>e.setAttribute("aria-pressed",ticks[i]===tick));
    draw();
  }
  function resize(){geom=size(canvas);draw();}
  function refresh(){
    if(local&&!running)window.L2B_DETAIL?.settle();
    const b=$("flow-play");
    b.setAttribute("aria-label",running?"Pause":"Play");b.title=running?"Pause":"Play";
    b.querySelector("path").setAttribute("d",running?"M6 5h4v14H6zM14 5h4v14h-4z":"M7 4l12 8-12 8z");
    $("flow-arrows").setAttribute("aria-pressed",arrows);
    $("flow-magnify").setAttribute("aria-pressed",magnify);
    $("lens-readout").hidden=!magnify;
    stage.classList.toggle("no-lens",!magnify);
    $("lens-text").textContent=pinned?"Pinned · 3×":"3× detail";
    schedule();
  }
  function schedule(){
    clearTimeout(timer);
    if(!running || !visible || document.hidden || document.querySelector("dialog[open]"))return;
    timer=setTimeout(()=>{
      tick=tick===200?20:tick+1;render();schedule();
    },(tick===20||tick===200?610:1000/(local?8:12))/speed);
  }
  function go(t,stop=true){
    tick=clamp(t,20,200);
    if(stop)running=false;
    render();refresh();
  }
  function play(){running=!running;refresh();}
  $("flow-seek").oninput=e=>go(Number(e.target.value));
  $("flow-play").onclick=play;
  $("flow-back").onclick=()=>go(tick-1);
  $("flow-forward").onclick=()=>go(tick+1);
  $("flow-speed").onchange=e=>{speed=Number(e.target.value);schedule();};
  $("flow-shade").onchange=e=>{mode=e.target.selectedIndex;selected=-1;updateKey();draw();};
  $("flow-arrows").onclick=()=>{arrows=!arrows;refresh();draw();};
  $("flow-magnify").onclick=()=>{magnify=!magnify;pinned=false;refresh();draw();};
  for(const t of ticks){
    const b=document.createElement("button");b.textContent="Day "+t/10;
    b.style.left=(t-20)/1.8+"%";
    b.onclick=()=>go(t);$("flow-marks").append(b);
  }
  document.querySelectorAll(".paper-sequence a").forEach((link,i)=>link.addEventListener("click",()=>go(ticks[i])));
  function aim(e){
    if(!lastPlot||!magnify||local)return;
    const r=canvas.getBoundingClientRect();
    const x=(e.clientX-r.left-lastPlot.dx)/lastPlot.scale,y=(e.clientY-r.top-lastPlot.dy)/lastPlot.scale;
    if(x<0||y<0||x>1000||y>800)return;
    focus=[x,y];draw();
  }
  canvas.addEventListener("pointermove",e=>{if(!pinned&&e.pointerType==="mouse")aim(e);});
  canvas.addEventListener("click",e=>{
    if(local){running=false;refresh();window.L2B_DETAIL?.pick(e,tick,geom);draw();return;}
    if(!magnify){magnify=true;pinned=false;}
    if(e.pointerType==="touch")pinned=false;
    pinned=!pinned;refresh();aim(e);draw();
  });
  canvas.addEventListener("keydown",e=>{
    if(e.key===" "){e.preventDefault();play();}
    if(["ArrowRight","ArrowLeft"].includes(e.key)){e.preventDefault();go(tick+(e.key==="ArrowRight"?1:-1));}
    if(e.key==="Escape"){pinned=false;refresh();draw();}
  });
  const grid=$("old-grid");
  $("grid-toggle").onclick=()=>{
    grid.hidden=!grid.hidden;
    $("grid-toggle").setAttribute("aria-expanded",!grid.hidden);
    if(!grid.hidden){running=false;refresh();grid.scrollIntoView({block:"start"});}
  };
  function expanded(){
    const full=document.fullscreenElement===stage||stage.classList.contains("theater");
    const b=$("flow-expand");b.title=full?"Exit full screen":"Full screen";b.setAttribute("aria-label",b.title);
    b.querySelector("path").setAttribute("d",full?"M4 9h5V4m6 0v5h5M4 15h5v5m6 0v-5h5":"M4 9V4h5m6 0h5v5M4 15v5h5m6 0h5v-5");
    requestAnimationFrame(resize);
  }
  $("flow-expand").onclick=async()=>{
    if(document.fullscreenElement){await document.exitFullscreen();return;}
    if(stage.classList.contains("theater"))stage.classList.remove("theater");
    else try{await stage.requestFullscreen();}catch{stage.classList.add("theater");}
    expanded();
  };
  document.addEventListener("fullscreenchange",expanded);
  document.addEventListener("keydown",e=>{if(e.key==="Escape"&&stage.classList.contains("theater")){stage.classList.remove("theater");expanded();}});
  document.addEventListener("visibilitychange",schedule);
  for(const dialog of document.querySelectorAll("dialog"))new MutationObserver(schedule).observe(dialog,{attributes:true,attributeFilter:["open"]});
  new ResizeObserver(resize).observe(canvas);
  new IntersectionObserver(([e])=>{visible=e.isIntersecting;schedule();},{threshold:0.12}).observe(stage);
  reduced.addEventListener("change",()=>{if(reduced.matches){running=false;refresh();}});
  stage.addEventListener("cell-view",e=>{
    local=Boolean(e.detail);stage.classList.toggle("is-detail",local);
    refresh();render();requestAnimationFrame(resize);
  });
  stage.addEventListener("seek-day",e=>go(Number(e.detail)));
  stage.addEventListener("run-cells",()=>{running=!reduced.matches;refresh();});
  updateKey();refresh();render();resize();
})();
