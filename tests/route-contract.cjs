const assert=require('node:assert/strict');
const {request,parse,proximity,compare,metres}=require('../js/rota-sozlesmesi.js');
const a={lat:40.76,lon:29.94},b={lat:40.76,lon:30.0},c={lat:40.78,lon:30.4};
const points=[a,b,c],geometry=points.map(p=>[p.lon,p.lat]),legs=[{distance:metres(a,b),duration:400},{distance:metres(b,c),duration:1800}];
function response(){return {code:'Ok',waypoints:points.map(p=>({location:[p.lon,p.lat],distance:0})),routes:[{distance:legs.reduce((n,l)=>n+l.distance,0),duration:2200,geometry:{type:'LineString',coordinates:geometry.map(c=>[...c])},legs:legs.map(l=>({...l}))}]}}
assert.match(request(points),/29\.940000,40\.760000;30\.000000,40\.760000;30\.400000,40\.780000/);
assert.match(request(points),/radiuses=100;100;100/);
assert.throws(()=>request([a,{lat:NaN,lon:30}]),/request_points/);
assert.throws(()=>request([a]),/request_points/);
const valid=parse(response(),points);
assert.equal(valid.legs.length,2);assert.equal(valid.access_verified,false);
const bad=(edit,error)=>{const r=response();edit(r);assert.throws(()=>parse(r,points),error)};
bad(r=>r.code='NoRoute',/route_response/);
bad(r=>r.waypoints[1].distance=101,/snap_distance/);
bad(r=>r.waypoints[1].location=[31,41],/snap_distance/);
bad(r=>r.routes[0].geometry.coordinates.reverse(),/route_endpoints/);
bad(r=>r.routes[0].geometry.coordinates.splice(1,1),/waypoint_order/);
bad(r=>r.routes[0].distance+=500,/leg_totals/);
bad(r=>r.routes[0].legs.pop(),/route_legs/);
bad(r=>{r.routes[0].distance*=2;r.routes[0].legs.forEach(l=>l.distance*=2)},/leg_geometry/);
bad(r=>r.routes[0].legs.reverse(),/leg_geometry/);
bad(r=>r.waypoints[0]=null,/route_response/);
bad(r=>r.routes[0]=null,/route_response/);
bad(r=>r.routes[0].legs[0]=null,/route_legs/);
bad(r=>{r.routes[0].distance*=1.008;r.routes[0].legs.forEach(l=>l.distance*=1.008)},/geometry_distance/);
bad(r=>r.routes[0].geometry.coordinates[1]=[40.76,30],/coordinate/);
const close=proximity([a,b],{lat:40.7601,lon:29.97});
assert.ok(close.geometry_offset_m>10&&close.geometry_offset_m<12);
assert.equal(close.road_detour_m,null);assert.equal(close.access_verified,false);
const zero=proximity([a,a],a);assert.equal(zero.geometry_offset_m,0);assert.equal(zero.along_geometry_m,0);
const loop=proximity([a,b,c,b,a],{lat:40.7601,lon:29.97});
assert.equal(loop.ambiguous,true);assert.equal(loop.candidates.length,2);assert.ok(loop.candidates[1].along_geometry_m-loop.candidates[0].along_geometry_m>500);
const dense=proximity([a,{lat:a.lat,lon:29.96},{lat:a.lat,lon:29.98},b],{lat:40.7601,lon:29.97});
assert.equal(dense.ambiguous,false);assert.equal(dense.candidates.length,1);
const demo=require('../js/ornek-yol-agi.js'),contract=require('../js/rota-sozlesmesi.js');
const meta={provider:'synthetic',profile:'driving',dataset:'demo-v2',options:'default'};
function route(stops,ctx=meta){const f=demo.fixture(stops);return parse(f.doc,f.points,ctx)}
const base=route(['A','C']),via=route(['A','S','C']);
const diff=compare(base,via);
assert.ok(diff.distance_difference_m>14000&&diff.distance_difference_m<16000);
assert.equal(diff.review_required,false);assert.equal(diff.access_verified,false);
assert.throws(()=>compare(base,route(['A','S','D'])),/route_endpoint_mismatch/);
assert.throws(()=>compare(base,route(['A','S','C'],{...meta,dataset:'other'})),/route_context_mismatch/);
assert.throws(()=>compare(base,route(['A','C'])),/route_via_count/);
assert.throws(()=>compare(base,{...via}),/route_comparison/);
assert.throws(()=>compare(base,route(['A','S','C'],null)),/route_comparison/);
assert.throws(()=>compare(route(['A','B','C']),route(['A','S','D','C'])),/route_via_order/);
const scenario=demo.scenario(contract);
assert.ok(Math.abs(scenario.base_m-base.distance_m)<.01);
assert.ok(Math.abs(scenario.via_m-via.distance_m)<.01);
assert.ok(Math.abs(scenario.extra_m-diff.distance_difference_m)<.01);
assert.ok(scenario.geometry_offset_m>55&&scenario.geometry_offset_m<56);
assert.equal(demo.shortest('B','A'),null);
assert.deepEqual(scenario.via_nodes,['A','B','C','D','E','S','B','C']);
// A faster base route can be longer; a negative signed distance is a review flag.
const long=demo.fixture(['A','C']);long.doc.routes[0].geometry.coordinates=demo.fixture(['A','S','C']).doc.routes[0].geometry.coordinates;
long.doc.routes[0].distance=via.distance_m;long.doc.routes[0].legs[0].distance=via.distance_m;
long.doc.routes[0].duration=100;long.doc.routes[0].legs[0].duration=100;
const longBase=parse(long.doc,long.points,meta);
const shortVia=route(['A','B','C']);
assert.ok(compare(longBase,shortVia).distance_difference_m<0);
assert.equal(compare(longBase,shortVia).review_required,true);
base.distance_m=1;assert.equal(compare(base,via).distance_difference_m,diff.distance_difference_m);
console.log('ROUTE CONTRACT PASS: context, same endpoints, ordered insertion, leg geometry, null responses, loop ambiguity, signed difference');
console.log('DIRECTED ROAD PASS',JSON.stringify(scenario));

// Carbon C-006: four previously valid-looking responses rejected by V10/V11.
const samePlaceBase=route(['A','S','C']),samePlaceVia=route(['A','S','S','C']);
const ambiguousInsertion=compare(samePlaceBase,samePlaceVia);
assert.equal(ambiguousInsertion.insertion_ambiguous,true);
assert.equal(ambiguousInsertion.inserted_index,null);
assert.equal(ambiguousInsertion.review_required,true);
assert.equal(compare(samePlaceBase,samePlaceVia,2).inserted_index,2);
assert.equal(compare(samePlaceBase,samePlaceVia,2).insertion_ambiguous,false);
assert.throws(()=>compare(samePlaceBase,samePlaceVia,0),/route_via_order/);
function customRoute(requested,snaps,line,legLengths){
 const legs=legLengths.map(distance=>({distance,duration:distance/15}));
 const doc={code:'Ok',waypoints:snaps.map((p,i)=>({location:[p.lon,p.lat],distance:metres(requested[i],p)})),
 routes:[{distance:legLengths.reduce((n,l)=>n+l,0),duration:legs.reduce((n,l)=>n+l.duration,0),legs,
 geometry:{type:'LineString',coordinates:line.map(p=>[p.lon,p.lat])}}]};
 return parse(doc,requested,meta);
}
const flatEnd={lat:a.lat,lon:30.1};
const flat=[a,b,flatEnd];
const collinear=customRoute(flat,flat,[a,flatEnd],[metres(a,b),metres(b,flatEnd)]);
assert.equal(collinear.legs.length,2);
const pass={lat:b.lat+.000018,lon:b.lon},turn={lat:b.lat+.025,lon:b.lon+.02};
const loopLine=[a,pass,turn,b,c];
const early=customRoute(points,points,loopLine,[metres(a,pass)+metres(pass,turn)+metres(turn,b),metres(b,c)]);
assert.equal(early.legs.length,2);
// A shifted snap is not the same verified access point: signed differences only with a review flag.
const shifted={lat:a.lat+.00009,lon:a.lon};
const dividedBase=customRoute([a,c],[a,c],[a,c],[metres(a,c)]);
const dividedVia=customRoute(points,[shifted,b,c],[shifted,b,c],[metres(shifted,b),metres(b,c)]);
const divided=compare(dividedBase,dividedVia,1);
assert.equal(divided.snap_shifted_review,true);
assert.equal(divided.review_required,true);
assert.equal(divided.access_verified,false);
const farShift={lat:a.lat+.0005,lon:a.lon};
const farVia=customRoute(points,[farShift,b,c],[farShift,b,c],[metres(farShift,b),metres(b,c)]);
assert.throws(()=>compare(dividedBase,farVia,1),/route_endpoint_mismatch/);
console.log('CARBON C-006 PASS: coincident stops, segment alignment, early pass, shifted snap review');
