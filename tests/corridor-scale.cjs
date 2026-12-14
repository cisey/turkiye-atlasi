/* Measure the existing synthetic releases; no external services or data. */
const assert=require('node:assert/strict');
const {webcrypto}=require('node:crypto');
const {readFileSync}=require('node:fs');
const {execFileSync}=require('node:child_process');
const {gzipSync}=require('node:zlib');
const {performance}=require('node:perf_hooks');
const path=require('node:path'),vm=require('node:vm');
const root=process.argv[2],scenario=process.argv[3];
assert.ok(root&&['balanced','skewed','spatial'].includes(scenario));
const index=JSON.parse(readFileSync(path.join(root,'index.json'),'utf8'));
const file=path.join(root,'corridor-index.json');
const context={crypto:webcrypto,TextEncoder,TextDecoder,Uint8Array,URL,location:{href:'http://localhost/atlas/yolculuk.html'}};
vm.createContext(context);
for(const name of ['js/scale-reader.js','js/corridor.js'])vm.runInContext(readFileSync(name,'utf8'),context);
const api=context.AtlasCorridor,rad=Math.PI/180,R=6371.0088;
const routes=[
 {name:'cross',points:[{lat:40,lon:29},{lat:40,lon:31}],radius:5,kind:''},
 {name:'away',points:[{lat:36,lon:35},{lat:36,lon:37}],radius:5,kind:''},
 {name:'diagonal_charge',points:[{lat:36,lon:27},{lat:40,lon:34},{lat:42,lon:42}],radius:25,kind:'sarj'}
];
function matcher({points,radius,kind}){
 const lat0=points.reduce((s,p)=>s+p.lat,0)/points.length;
 const xy=p=>[p.lon*rad*R*Math.cos(lat0*rad),p.lat*rad*R];
 const line=points.map(xy);
 return row=>{
  if(kind&&row.type!==kind)return false;
  const [x,y]=xy(row);
  for(let i=1;i<line.length;i++){
   const [ax,ay]=line[i-1],[bx,by]=line[i],dx=bx-ax,dy=by-ay;
   const len=dx*dx+dy*dy,t=len?Math.max(0,Math.min(1,((x-ax)*dx+(y-ay)*dy)/len)):0;
   if(Math.hypot(x-ax-t*dx,y-ay-t*dy)<=radius+1e-8)return true;
  }
  return false;
 };
}
(async()=>{
 const started=performance.now();
 const build=JSON.parse(execFileSync('python3',['-m','scripts.corridor_index',root,index.release,file],{encoding:'utf8'}));
 const buildMs=performance.now()-started,raw=readFileSync(file),opened=performance.now();
 const pages=await api.open(new Uint8Array(raw),index,build.sha256);
 const openMs=performance.now()-opened;
 assert.equal(build.release,index.release);assert.equal(build.bytes,raw.length);
 assert.equal(pages.length,build.pages);assert.ok(raw.length<=256*1024);
 const cases=routes.map(route=>{
  const t=performance.now(),choice=api.select(pages,route.points,route.radius,route.kind);
  const selectMs=performance.now()-t;
  assert.ok(choice.selected.length<=4&&choice.selectedRecords<=1000);
  const ordered=api.candidates(pages,route.points,route.radius,route.kind);
  const scanned=new Set();let offset=0,batches=0;
  while(offset<ordered.length){
   const chunk=api.batch(ordered,offset);assert.ok(chunk.selected.length<=4&&chunk.selectedRecords<=1000&&chunk.next>offset);
   for(const p of chunk.selected){assert.ok(!scanned.has(api.key(p)));scanned.add(api.key(p))}
   offset=chunk.next;batches++;
  }
  assert.equal(scanned.size,choice.candidatePages);
  return {route,choice,selectMs,match:matcher(route),selected:new Set(choice.selected.map(api.key)),scanned,batches,truthPages:0,truthRecords:0,bboxPages:0,selectedTruthRecords:0,selectedRawBytes:0,progressiveTruthRecords:0};
 });
 let records=0;
 for(const p of pages){
  const [code,kind,district,n,count]=p;
  const rawPage=readFileSync(path.join(root,'releases',index.release,'data',code,kind,district,String(n).padStart(4,'0')+'.json'));
  const rows=JSON.parse(rawPage).records;assert.equal(rows.length,count);records+=count;
  for(const c of cases){
   const {route}=c,hit=api.select([p],route.points,route.radius,route.kind).candidatePages===1;
   const actual=rows.filter(c.match).length;
   if(hit)c.bboxPages++;
   if(actual){assert.ok(hit,'bbox omitted a true match');c.truthPages++;c.truthRecords+=actual}
   if(c.selected.has(api.key(p))){c.selectedTruthRecords+=actual;c.selectedRawBytes+=rawPage.length}
   if(c.scanned.has(api.key(p)))c.progressiveTruthRecords+=actual;
  }
 }
 assert.equal(records,index.count);
 for(const c of cases){assert.equal(c.bboxPages,c.choice.candidatePages);assert.equal(c.progressiveTruthRecords,c.truthRecords,'continuation must cover every true match')}
 console.log('CORRIDOR SCALE '+JSON.stringify({
  scenario,records,pages:pages.length,metadata_raw_bytes:raw.length,metadata_gzip_bytes:gzipSync(raw).length,
  build_verify_disk_ms:Math.round(buildMs),open_verify_ms:Number(openMs.toFixed(2)),
  routes:cases.map(c=>({name:c.route.name,radius_km:c.route.radius,kind:c.route.kind||'all',bbox_pages:c.bboxPages,
   true_pages:c.truthPages,true_records:c.truthRecords,selected_pages:c.choice.selected.length,omitted_pages:c.choice.omittedPages,
   selected_records:c.choice.selectedRecords,selected_true_records:c.selectedTruthRecords,selected_raw_bytes:c.selectedRawBytes,
   progressive_batches:c.batches,progressive_true_records:c.progressiveTruthRecords,select_ms:Number(c.selectMs.toFixed(2))})),synthetic:true,publication_approved:false
 }));
})().catch(e=>{console.error(e);process.exitCode=1});
