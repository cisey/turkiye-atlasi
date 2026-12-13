/* OSRM response contract for private route research. No automatic network access. */
(function(root){
'use strict';
const fail=code=>{throw Error(code)};
const num=(n,min,max)=>typeof n==='number'&&Number.isFinite(n)&&n>=min&&n<=max;
const point=p=>p&&num(p.lat,35,43)&&num(p.lon,25,46);
const rad=x=>x*Math.PI/180;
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
function parse(doc,points){
 request(points);
 if(!doc||doc.code!=='Ok'||!Array.isArray(doc.routes)||doc.routes.length!==1||!Array.isArray(doc.waypoints)||doc.waypoints.length!==points.length)fail('route_response');
 const snapped=doc.waypoints.map((w,i)=>{
  const p=coordinate(w.location);if(!num(w.distance,0,100)||metres(points[i],p)>105||Math.abs(metres(points[i],p)-w.distance)>5)fail('snap_distance');
  return p;
 });
 const r=doc.routes[0];
 if(!num(r.distance,0,5000000)||!num(r.duration,0,604800)||r.geometry?.type!=='LineString'||!Array.isArray(r.geometry.coordinates)||r.geometry.coordinates.length<2||r.geometry.coordinates.length>100000)fail('route_geometry');
 const geometry=r.geometry.coordinates.map(coordinate);
 if(metres(geometry[0],snapped[0])>5||metres(geometry[geometry.length-1],snapped[snapped.length-1])>5)fail('route_endpoints');
 if(!Array.isArray(r.legs)||r.legs.length!==points.length-1||!r.legs.every(l=>num(l.distance,0,5000000)&&num(l.duration,0,604800)))fail('route_legs');
 const sum=k=>r.legs.reduce((n,l)=>n+l[k],0);
 if(Math.abs(sum('distance')-r.distance)>Math.max(2,r.distance*0.001)||Math.abs(sum('duration')-r.duration)>Math.max(2,r.duration*0.001))fail('leg_totals');
 let cursor=0;for(const p of snapped){while(cursor<geometry.length&&metres(geometry[cursor],p)>5)cursor++;if(cursor===geometry.length)fail('waypoint_order')}
 let length=0;for(let i=1;i<geometry.length;i++)length+=metres(geometry[i-1],geometry[i]);
 if(Math.abs(length-r.distance)>Math.max(100,r.distance*.05))fail('geometry_distance');
 return {distance_m:r.distance,duration_s:r.duration,geometry,legs:r.legs.map(l=>({distance_m:l.distance,duration_s:l.duration})),access_verified:false,traffic_verified:false};
}
function proximity(geometry,p){
 if(!Array.isArray(geometry)||geometry.length<2||geometry.length>100000||!geometry.every(point)||!point(p))fail('geometry');
 const xy=q=>[(q.lon-p.lon)*111320*Math.cos(rad(p.lat)),(q.lat-p.lat)*110574];
 let best=null,along=0;
 for(let i=1;i<geometry.length;i++){
  const a=xy(geometry[i-1]),b=xy(geometry[i]),dx=b[0]-a[0],dy=b[1]-a[1],d=dx*dx+dy*dy;
  const t=d?Math.max(0,Math.min(1,-(a[0]*dx+a[1]*dy)/d)):0;
  const off=Math.hypot(a[0]+t*dx,a[1]+t*dy),len=metres(geometry[i-1],geometry[i]);
  if(!best||off<best.geometry_offset_m)best={geometry_offset_m:off,along_geometry_m:along+t*len,segment:i-1,road_detour_m:null,access_verified:false};
  along+=len;
 }
 return best;
}
function compare(base,via){
 if(!base||!via||!num(base.distance_m,0,5000000)||!num(via.distance_m,0,5000000)||!num(base.duration_s,0,604800)||!num(via.duration_s,0,604800))fail('route_comparison');
 // Signed differences, not a guaranteed detour: routing can select different roads.
 return {distance_difference_m:via.distance_m-base.distance_m,duration_difference_s:via.duration_s-base.duration_s,access_verified:false};
}
const api=Object.freeze({request,parse,proximity,compare,metres});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.AtlasRouteContract=api;
})(globalThis);
