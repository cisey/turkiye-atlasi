const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const ctx={};vm.createContext(ctx);
vm.runInContext(fs.readFileSync('experiments/v14-discovery/corridor.js','utf8'),ctx);
const {plan}=ctx.AtlasCorridor,R=6371008.8,rad=Math.PI/180;
const pt=(lat,lon)=>({lat,lon});
// Independent exhaustive oracle: no spatial pruning.
function brute(route,p){
 const xy=q=>[(q.lon-p.lon)*rad*R*Math.cos(p.lat*rad),(q.lat-p.lat)*rad*R];
 let best=Infinity;
 for(let i=1;i<route.length;i++){
  const [ax,ay]=xy(route[i-1]),[bx,by]=xy(route[i]),dx=bx-ax,dy=by-ay,den=dx*dx+dy*dy;
  const t=den?Math.max(0,Math.min(1,-(ax*dx+ay*dy)/den)):0;
  best=Math.min(best,Math.hypot(ax+t*dx,ay+t*dy));
 }
 return best;
}
const route=[pt(35,25),pt(43,46)],diagonal=plan(route,2000);
assert.ok(diagonal.groups.length<50,'diagonal avoids its full enclosing rectangle');
assert.equal(diagonal.hit(pt(35,25)).geometry_offset_m,0);
assert.equal(diagonal.hit(pt(43,46)).geometry_offset_m,0);
assert.equal(diagonal.hit(pt(35,46)),null);
const horizontal=plan([pt(40,30),pt(40,31)],1000);
const near=horizontal.hit(pt(40+500/(R*rad),30.5));
assert.ok(Math.abs(near.geometry_offset_m-500)<1e-6);
assert.equal(near.road_detour_m,null);assert.equal(near.access_verified,false);
assert.equal(horizontal.hit(pt(40+1100/(R*rad),30.5)),null);
const repeated=plan([pt(40,30),pt(40,31),pt(40,30)],10);
assert.equal(repeated.hit(pt(40,30.5)).segment,0);
const stationary=plan([pt(43,46),pt(43,46)],0);
assert.equal(stationary.hit(pt(43,46)).geometry_offset_m,0);
assert.equal(stationary.hit(pt(42.999,46)),null);
for(const invalid of [[],[pt(40,30)],Array(4097).fill(pt(40,30)),[pt(34,30),pt(40,31)],[pt(NaN,30),pt(40,31)]])
 assert.throws(()=>plan(invalid,500),/corridor_geometry/);
for(const width of [-1,50001,NaN,'500'])assert.throws(()=>plan(route,width),/corridor_width/);
let seed=12345;const rnd=()=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296};
let checked=0;
for(let k=0;k<20;k++){
 const line=Array.from({length:8},()=>pt(35+8*rnd(),25+21*rnd())),width=[0,50,500,5000,50000][k%5],model=plan(line,width);
 const points=Array.from({length:500},()=>pt(35+8*rnd(),25+21*rnd()));
 // Include exact points on segments and grid/domain edges, not only random far points.
 for(let j=1;j<line.length;j++){const a=line[j-1],b=line[j];points.push(a,b,pt((a.lat+b.lat)/2,(a.lon+b.lon)/2))}
 for(let y=35;y<=43;y++)for(let x=25;x<=46;x++)points.push(pt(y,x));
 for(const p of points){
  const expected=brute(line,p),actual=model.hit(p);
  assert.equal(Boolean(actual),expected<=width+1e-6,'pruning must not omit a matching point');
  if(actual)assert.ok(Math.abs(actual.geometry_offset_m-expected)<1e-5);
  checked++;
 }
}
const mutable=[pt(40,30),pt(40,31)],saved=plan(mutable,1);
mutable[0].lat=35;assert.ok(saved.hit(pt(40,30)));
console.log('CORRIDOR GEOMETRY PASS '+checked+' oracle comparisons, grid edges, repeated segments, bounded inputs and diagonal pruning');
