/* Synthetic geometry corridor, not road access, detour or travel time. */
(() => {
'use strict';
const R=6371008.8,RAD=Math.PI/180,DEG=R*RAD,EPS=1e-9;
const MAX_POINTS=4096,MAX_WIDTH=50000;
const check=(ok,code)=>{if(!ok)throw Error(code)};
const point=p=>p&&Number.isFinite(p.lat)&&p.lat>=35&&p.lat<=43&&Number.isFinite(p.lon)&&p.lon>=25&&p.lon<=46;
const group=(y,x)=>String(y).padStart(2,'0')+'-'+String(x).padStart(2,'0');
const iy=lat=>Math.min(7,Math.max(0,Math.floor(lat-35)));
const ix=lon=>Math.min(20,Math.max(0,Math.floor(lon-25)));
function metres(a,b){
 const h=Math.sin((b.lat-a.lat)*RAD/2)**2+Math.cos(a.lat*RAD)*Math.cos(b.lat*RAD)*Math.sin((b.lon-a.lon)*RAD/2)**2;
 return 2*R*Math.asin(Math.sqrt(Math.max(0,Math.min(1,h))));
}
// Conservative rectangle intersection for the represented lon/lat segment.
// Expand by the maximum latitude/longitude offset in this synthetic domain.
function intersects(a,b,s,w,n,e){
 let lo=0,hi=1;
 for(const [start,end,min,max] of [[a.lat,b.lat,s,n],[a.lon,b.lon,w,e]]){
  const d=end-start;
  if(d===0){if(start<min||start>max)return false;continue}
  const t1=(min-start)/d,t2=(max-start)/d;
  lo=Math.max(lo,Math.min(t1,t2));hi=Math.min(hi,Math.max(t1,t2));
  if(lo>hi+EPS)return false;
 }
 return true;
}
function plan(geometry,width){
 check(Array.isArray(geometry)&&geometry.length>=2&&geometry.length<=MAX_POINTS&&geometry.every(point),'corridor_geometry');
 check(Number.isFinite(width)&&width>=0&&width<=MAX_WIDTH,'corridor_width');
 const points=geometry.map(p=>({lat:p.lat,lon:p.lon}));
 const dy=width/DEG+EPS,dx=width/(DEG*Math.cos(43*RAD))+EPS;
 const byCell=new Map();let along=0;
 for(let i=1;i<points.length;i++){
  const a=points[i-1],b=points[i],length=metres(a,b),segment={a,b,length,along,index:i-1};
  along+=length;
  const y0=iy(Math.min(a.lat,b.lat)-dy),y1=iy(Math.max(a.lat,b.lat)+dy);
  const x0=ix(Math.min(a.lon,b.lon)-dx),x1=ix(Math.max(a.lon,b.lon)+dx);
  for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
   if(!intersects(a,b,35+y-dy,25+x-dx,36+y+dy,26+x+dx))continue;
   const key=group(y,x);if(!byCell.has(key))byCell.set(key,[]);byCell.get(key).push(segment);
  }
 }
 const groups=Object.freeze([...byCell.keys()].sort());
 function hit(p){
  check(point(p),'corridor_point');
  const candidates=byCell.get(group(iy(p.lat),ix(p.lon)))||[];
  const scale=DEG*Math.cos(p.lat*RAD);
  let best=null;
  for(const s of candidates){
   const ax=(s.a.lon-p.lon)*scale,ay=(s.a.lat-p.lat)*DEG;
   const dx=(s.b.lon-s.a.lon)*scale,dy=(s.b.lat-s.a.lat)*DEG;
   const d=dx*dx+dy*dy,t=d?Math.max(0,Math.min(1,-(ax*dx+ay*dy)/d)):0;
   const off=Math.hypot(ax+t*dx,ay+t*dy);
   if(off<=width+1e-6&&(!best||off<best.geometry_offset_m-1e-6)){
    best={geometry_offset_m:off,along_geometry_m:s.along+t*s.length,segment:s.index};
   }
  }
  if(!best)return null;
  return Object.freeze({...best,road_detour_m:null,access_verified:false,traffic_verified:false});
 }
 return Object.freeze({groups,hit,geometry_length_m:along,width_m:width,metric:'point-centered-equirectangular-v1'});
}
globalThis.AtlasCorridor=Object.freeze({plan});
})();
