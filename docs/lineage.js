// Both zoom levels share the same branch origins and trajectories.
(() => {
  "use strict";
  const keys=[20,50,100,150,200];
  function makeTable(src,key){
    let links={}, nextId=0;
    return src.paths.map((rows,i)=>{
      const following={}, a=keys[i], b=keys[i+1];
      const events=rows.map(([first,last,t,x,y,bow])=>{
        const u=first?src.points[a/10][first-1]:null;
        const v=last?src.points[b/10][last-1]:null;
        const id=links[first]||(++nextId);
        if(last)following[last]=id;
        return {u,v,id,t,x,y,bow,begin:u?a:t,end:v?b:t,type:!u?1:(!v?2:0)};
      });
      const parents=new Map(events.filter(e=>e.u&&e.v).map(e=>[e.u[0],e]));
      const extra=new Map(events.filter(e=>!e.u).map(e=>[e.v[0],e]));
      for(const [child,origin,split,bend] of window.L2B_BRANCHES[key][i]){
        const parent=parents.get(origin),e=extra.get(child);
        const [x,y]=point(parent,split);
        Object.assign(e,{parent,t:split,begin:split,x,y,bow:bend});
        parents.delete(origin);extra.delete(child);
      }
      if(extra.size)throw new Error("Missing branch origin");
      links=following;return events;
    });
  }
  const tables=Object.fromEntries(Object.entries(window.L2B_PATHS).map(([key,d])=>[key,makeTable(d,key)]));
  function curve(k,m,l,f,r){
    const left=(m-k)/f,right=(l-m)/(1-f);
    const tangent=left*right>0?2*left*right/(left+right):0;
    if(r<=f){
      const t=r/f;
      return k+(m-k)*t+t*t*(t-1)*f*(tangent-left);
    }
    const t=(r-f)/(1-f);
    return m+(l-m)*t+t*(t-1)**2*(1-f)*(tangent-right);
  }
  function point(e,t){
    if(t<e.begin||t>e.end)return null;
    const r=(t-e.begin)/(e.end-e.begin),u=e.u,v=e.v;
    if(u&&v){
      const f=(e.t-e.begin)/(e.end-e.begin);
      return [curve(u[1],e.x,v[1],f,r),curve(u[2],e.y,v[2],f,r),1];
    }
    if(e.parent){
      const [px,py]=point(e.parent,t),dx=v[1]-e.x,dy=v[2]-e.y;
      const arch=4*r*(1-r)*e.bow/Math.max(1,Math.hypot(dx,dy));
      return [(1-r)*px+r*v[1]-dy*arch,(1-r)*py+r*v[2]+dx*arch,Math.min(1,(t-e.begin)/Math.min(5,e.end-e.begin))];
    }
    const x=u?u[1]:e.x,y=u?u[2]:e.y;
    const dx=(v?v[1]:e.x)-x,dy=(v?v[2]:e.y)-y;
    const arch=4*r*(1-r)*e.bow/Math.max(1,Math.hypot(dx,dy));
    const k=u?e.end-t:t-e.begin;
    return [x+r*dx-dy*arch,y+r*dy+dx*arch,Math.min(1,(k+1)/Math.min(4,e.end-e.begin+1))];
  }
  function project(g,n,j,t){
    const r=(t-keys[j])/(keys[j+1]-keys[j]);
    for(const [name,series] of Object.entries(tables)){
      const d=window.L2B_PATHS[name], scale=d.width/1000;
      const cx=d.centers[j][0]*(1-r)+d.centers[j+1][0]*r,cy=d.centers[j][1];
      for(const e of series[j]){
        const i=e.u?e.u[5]:n+e.parent.u[5],p=point(e,t);
        g.radius[i]=p?Math.sqrt(p[2]):0;
        if(!p)continue;
        g.u[i]=cx+(p[0]-500)*scale;g.v[i]=cy+(p[1]-500)*scale;
      }
    }
  }
  window.L2B_LINEAGE={tables,point,project};
})();
