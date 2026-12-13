/* OSRM response contract for private route research. No automatic network access. */
(function(root){
'use strict';
const fail=code=>{throw Error(code)};
const num=(n,min,max)=>typeof n==='number'&&Number.isFinite(n)&&n>=min&&n<=max;
const point=p=>p&&num(p.lat,35,43)&&num(p.lon,25,46);
const rad=x=>x*Math.PI/180;
const object=x=>x!==null&&typeof x==='object'&&!Array.isArray(x);
const validated=new WeakMap();
const token=x=>typeof x==='string'&&/^[A-Za-z0-9_.:-]{1,128}$/.test(x);
function context(c){if(!object(c)||!['provider','profile','dataset','options'].every(k=>token(c[k])))fail('route_context');return Object.freeze({provider:c.provider,profile:c.profile,dataset:c.dataset,options:c.options})}
function metres(a,b){
 const h=Math.sin(rad(b.lat-a.lat)/2)**2+Math.cos(rad(a.lat))*Math.cos(rad(b.lat))*Math.sin(rad(b.lon-a.lon)/2)**2;
 return 12742017.6*Math.asin(Math.sqrt(Math.min(1,Math.max(0,h))));
}
function coordinate(c){
 if(!Array.isArray(c)||c.length!==2||!point({lat:c[1],lon:c[0]}))fail('coordinate');
 return {lat:c[1],lon:c[0]};
}
function request(points){
 if(!Array.isArray(points)||points.length<2||points.length>12||!points.every(point))fail('request_points');
 // No implicit service host or credentials. Deployment decides the authorized endpoint.
 return 'route/v1/driving/'+points.map(p=>p.lon.toFixed(6)+','+p.lat.toFixed(6)).join(';')+'?overview=full&geometries=geojson&steps=false&alternatives=false&radiuses='+points.map(()=>100).join(';');
}
// Project onto the represented line, preserving repeated passes along cumulative distance.
function alignmentCandidates(geometry,cumulative,p){
 const xy=q=>[rad(q.lon-p.lon)*6371008.8*Math.cos(rad(p.lat)),rad(q.lat-p.lat)*6371008.8];
 const result=[];
 let a=xy(geometry[0]);
 for(let i=1;i<geometry.length;i++){
  const b=xy(geometry[i]),dx=b[0]-a[0],dy=b[1]-a[1],den=dx*dx+dy*dy;
  const t=den?Math.max(0,Math.min(1,-(a[0]*dx+a[1]*dy)/den)):0;
  if(Math.hypot(a[0]+t*dx,a[1]+t*dy)<=5){
   const along=cumulative[i-1]+t*(cumulative[i]-cumulative[i-1]);
   if(!result.length||along-result[result.length-1]>.01)result.push(along);
  }
  a=b;
 }
 return result;
}
// Monotonic dynamic programming: keep reachable positions, bounded linear sweep per leg.
// A waypoint may occupy the same position as its predecessor for a legitimate zero leg.
function alignLegs(geometry,cumulative,snapped,legs){
 let previous=[{along:0,count:1}];
 for(let i=1;i<snapped.length;i++){
  const candidates=i===snapped.length-1?[cumulative[cumulative.length-1]]:alignmentCandidates(geometry,cumulative,snapped[i]);
  if(!candidates.length)fail('waypoint_order');
  const target=legs[i-1].distance,low=Math.max(0,(target-50)/1.01),high=(target+50)/.99;
  let left=0,right=0,ways=0;const next=[];
  for(const along of candidates){
   const min=along-high-1e-7,max=along-low+1e-7;
   while(right<previous.length&&previous[right].along<=max)ways+=previous[right++].count;
   while(left<right&&previous[left].along<min)ways-=previous[left++].count;
   if(ways>0)next.push({along,count:Math.min(2,ways)});
  }
  if(!next.length)fail('leg_geometry');
  previous=next;
 }
 return previous[0].count>1;
}
function parse(doc,points,metadata=null){
 request(points);
 if(!doc||doc.code!=='Ok'||!Array.isArray(doc.routes)||doc.routes.length!==1||!Array.isArray(doc.waypoints)||doc.waypoints.length!==points.length)fail('route_response');
 if(!doc.waypoints.every(object)||!object(doc.routes[0]))fail('route_response');
 const snapped=doc.waypoints.map((w,i)=>{
  const p=coordinate(w.location);if(!num(w.distance,0,100)||metres(points[i],p)>105||Math.abs(metres(points[i],p)-w.distance)>5)fail('snap_distance');
  return p;
 });
 const r=doc.routes[0];
 if(!num(r.distance,0,5000000)||!num(r.duration,0,604800)||r.geometry?.type!=='LineString'||!Array.isArray(r.geometry.coordinates)||r.geometry.coordinates.length<2||r.geometry.coordinates.length>100000)fail('route_geometry');
 const geometry=r.geometry.coordinates.map(coordinate);
 if(metres(geometry[0],snapped[0])>5||metres(geometry[geometry.length-1],snapped[snapped.length-1])>5)fail('route_endpoints');
 if(!Array.isArray(r.legs)||r.legs.length!==points.length-1||!r.legs.every(l=>object(l)&&num(l.distance,0,5000000)&&num(l.duration,0,604800)))fail('route_legs');
 const sum=k=>r.legs.reduce((n,l)=>n+l[k],0);
 if(Math.abs(sum('distance')-r.distance)>Math.max(2,r.distance*0.001)||Math.abs(sum('duration')-r.duration)>Math.max(2,r.duration*0.001))fail('leg_totals');
 const cumulative=[0];for(let i=1;i<geometry.length;i++)cumulative.push(cumulative[i-1]+metres(geometry[i-1],geometry[i]));
 const geometry_alignment_ambiguous=alignLegs(geometry,cumulative,snapped,r.legs);
 const length=cumulative[cumulative.length-1];
 if(Math.abs(length-r.distance)>50+length*.005)fail('geometry_distance');
 const result={distance_m:r.distance,duration_s:r.duration,geometry,legs:r.legs.map(l=>({distance_m:l.distance,duration_s:l.duration})),snapped:snapped.map(p=>({...p})),geometry_alignment_ambiguous,access_verified:false,traffic_verified:false};
 // Only objects issued by this parser can be compared. Copy input metadata and points.
 validated.set(result,{context:metadata===null?null:context(metadata),requested:points.map(p=>({lat:p.lat,lon:p.lon})),snapped:snapped.map(p=>({...p})),distance_m:r.distance,duration_s:r.duration,geometry_alignment_ambiguous});
 return result;
}
function proximity(geometry,p){
 if(!Array.isArray(geometry)||geometry.length<2||geometry.length>100000||!geometry.every(point)||!point(p))fail('geometry');
 const xy=q=>[rad(q.lon-p.lon)*6371008.8*Math.cos(rad(p.lat)),rad(q.lat-p.lat)*6371008.8];
 let best=null,along=0;const segments=[];
 for(let i=1;i<geometry.length;i++){
  const a=xy(geometry[i-1]),b=xy(geometry[i]),dx=b[0]-a[0],dy=b[1]-a[1],d=dx*dx+dy*dy;
  const t=d?Math.max(0,Math.min(1,-(a[0]*dx+a[1]*dy)/d)):0;
  const off=Math.hypot(a[0]+t*dx,a[1]+t*dy),len=metres(geometry[i-1],geometry[i]);
  const hit={geometry_offset_m:off,along_geometry_m:along+t*len,segment:i-1};
  segments.push(hit);if(!best||off<best.geometry_offset_m)best=hit;
  along+=len;
 }
 // Retain distinct local minima, not every adjacent segment on a dense polyline.
 const minima=[];const limit=Math.max(150,best.geometry_offset_m+25);
 for(let i=0;i<segments.length;i++){
  const h=segments[i],d=h.geometry_offset_m;
  if(d>limit||d>(segments[i-1]?.geometry_offset_m??Infinity)||d>(segments[i+1]?.geometry_offset_m??Infinity))continue;
  if(minima.length&&h.along_geometry_m-minima[minima.length-1].along_geometry_m<=1)continue;
  minima.push(h);
 }
 const ambiguous=minima.length>1&&minima[minima.length-1].along_geometry_m-minima[0].along_geometry_m>500;
 return {...best,candidates:minima.slice(0,64),candidates_truncated:minima.length>64,ambiguous,road_detour_m:null,access_verified:false};
}
function compare(base,via,insertedIndex=null){
 const a=validated.get(base),b=validated.get(via);
 if(!a||!b||!a.context||!b.context)fail('route_comparison');
 if(Object.keys(a.context).some(k=>a.context[k]!==b.context[k]))fail('route_context_mismatch');
 // Request positions must remain the same. A changed snap is not verified access.
 const same=(i,j)=>metres(a.requested[i],b.requested[j])<=1;
 const shift=(i,j)=>metres(a.snapped[i],b.snapped[j]);
 const ai=a.requested.length-1,bi=b.requested.length-1;
 if(!same(0,0)||!same(ai,bi)||shift(0,0)>25||shift(ai,bi)>25)fail('route_endpoint_mismatch');
 if(b.requested.length!==a.requested.length+1)fail('route_via_count');
 if(insertedIndex!==null&&(!Number.isInteger(insertedIndex)||insertedIndex<1||insertedIndex>=bi))fail('route_via_order');
 const matches=[];
 for(let skip=1;skip<bi;skip++){
  if(insertedIndex!==null&&skip!==insertedIndex)continue;
  if(!a.requested.every((_,i)=>same(i,i<skip?i:i+1)))continue;
  const maxShift=a.requested.reduce((n,_,i)=>Math.max(n,shift(i,i<skip?i:i+1)),0);
  if(maxShift<=25)matches.push({skip,maxShift});
 }
 if(!matches.length)fail('route_via_order');
 const insertion_ambiguous=matches.length>1;
 // Any plausible alignment with changed snaps should be flagged, not called a verified detour.
 const snap_shifted_review=matches.some(m=>m.maxShift>5);
 const geometry_alignment_ambiguous=a.geometry_alignment_ambiguous||b.geometry_alignment_ambiguous;
 const distance=b.distance_m-a.distance_m,duration=b.duration_s-a.duration_s;
 return {distance_difference_m:distance,duration_difference_s:duration,
 inserted_index:insertion_ambiguous?null:matches[0].skip,insertion_ambiguous,snap_shifted_review,geometry_alignment_ambiguous,
 review_required:insertion_ambiguous||snap_shifted_review||geometry_alignment_ambiguous||distance < -Math.max(50,a.distance_m*.005)||duration < -Math.max(5,a.duration_s*.005),
 access_verified:false};
}
const api=Object.freeze({request,parse,proximity,compare,metres});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.AtlasRouteContract=api;
})(globalThis);
