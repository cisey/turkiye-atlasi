const assert=require('node:assert/strict');
const {webcrypto}=require('node:crypto');
const fs=require('node:fs'),os=require('node:os'),path=require('node:path'),vm=require('node:vm');
const {execFileSync}=require('node:child_process');
const temp=fs.mkdtempSync(path.join(os.tmpdir(),'atlas-discovery-'));
const base='http://127.0.0.1/turkiye-atlasi/';
(async()=>{
 const pins=JSON.parse(execFileSync('python3',['experiments/v14-discovery/discovery_fixture.py',temp,...(process.argv.includes('--segmented')?['--segmented']:[])],{encoding:'utf8'}));
 const requests=[];let corrupt=null,missing=null;
 const ctx={crypto:webcrypto,TextEncoder,TextDecoder,Uint8Array,URL,AbortController,setTimeout,clearTimeout,
  location:{href:base+'demo.html'},fetch:async url=>{
   assert.ok(url.href.startsWith(base));const rel=url.href.slice(base.length);requests.push(rel);
   if(missing&&rel.includes(missing))return new Response('missing',{status:404});
   return new Response(corrupt&&rel.includes(corrupt)?Buffer.from('{}'):fs.readFileSync(path.join(temp,rel)));
  }};
 vm.createContext(ctx);
 for(const file of ['js/scale-reader.js','experiments/v14-discovery/corridor.js','experiments/v14-discovery/discovery-reader.js'])vm.runInContext(fs.readFileSync(file,'utf8'),ctx);
 const api=ctx.AtlasDiscoveryReader;
 await assert.rejects(api.open(),/discovery_pin_required/);assert.equal(requests.length,0);
 await assert.rejects(api.open(undefined,{...pins,expectedRelease:'0'.repeat(64)}),/discovery_pin_mismatch/);
 const start=requests.length,reader=await api.open(undefined,pins);
 assert.equal(requests.length-start,2);assert.equal(reader.index.count,2000);
 async function collect(cursor,expected){
  const ids=new Set();let steps=0,first=null,last;
  do{
   const before=requests.length;last=await cursor.next();steps++;
   assert.ok(last.requests<=4&&last.examined<=1000&&last.results.length<=50);
   assert.equal(requests.length-before,last.requests);
   for(const row of last.results){assert.ok(!ids.has(row.id));ids.add(row.id);first??=row}
   assert.ok(steps<=100);
  }while(last.status==='partial');
  assert.equal(ids.size,expected);
  const done=await cursor.next();assert.equal(done.status,'complete');assert.equal(done.results.length,0);assert.equal(done.requests,0);
  return first;
 }
 const first=await collect(await reader.search('İZMİT'),750);
 assert.equal((await reader.resolve(first)).record.id,first.id);
 await assert.rejects(reader.resolve({...first,key:'fake'}),/discovery_candidate_mismatch/);
 await collect(await reader.search('ızmıt çeş'),750);
 await collect(await reader.search('SArJ'),250);
 await collect(await reader.search('😀 ' + 'b'),250);
 await collect(await reader.search('absent'),0);
 await assert.rejects(reader.search('a'),/search_query_length/);
 const boundary=await collect(reader.bbox(35,25,36,26),1000);
 assert.equal((await reader.resolve(boundary)).record.id,boundary.id);
 await assert.rejects(reader.resolve({...boundary,lat:40}),/discovery_candidate_mismatch/);
 await collect(reader.bbox(43,46,43,46),500);
 await collect(reader.bbox(35,25,43,46),2000);
 assert.throws(()=>reader.bbox(34,25,36,26),/bbox_bounds/);
 const route=[{lat:35,lon:25},{lat:36,lon:26}],plan=ctx.AtlasCorridor.plan(route,0);
 const routeStart=requests.length,routeHit=await collect(reader.corridor(route,0),1000);
 assert.equal(routeHit.road_detour_m,null);assert.equal(routeHit.access_verified,false);
 assert.ok(routeHit.geometry_offset_m<=1e-6);
 assert.ok(requests.slice(routeStart).every(p=>{const m=p.match(/\/cells\/([^/]+)\//);return m&&plan.groups.includes(m[1])}));
 assert.equal((await reader.resolve(routeHit)).record.id,routeHit.id);
 const routeRetry=reader.corridor(route,0);
 missing='/cells/';await assert.rejects(routeRetry.next(),/discovery_http_404/);missing=null;
 await collect(routeRetry,1000);
 console.log('CORRIDOR CURSOR PASS: 1000 matching IDs, bounded reads, unrelated cells omitted, selection verification and transactional retry');
 if(process.argv.includes('--segmented')){
  assert.ok(requests.some(p=>p.includes('/directories/')),'segmented directories actually read');
  const segmentedRetry=await reader.search('izmit');
  missing='/directories/';await assert.rejects(segmentedRetry.next(),/discovery_http_404/);missing=null;
  await collect(segmentedRetry,750);
  const corruptBlock=await reader.search('izmit');
  corrupt='/directories/';await assert.rejects(corruptBlock.next(),/discovery_digest/);corrupt=null;
  await collect(corruptBlock,750);
 }
 const beforeOverview=requests.length;
 const national=reader.overview(35,25,43,46);
 assert.equal(national.lower,2000);assert.equal(national.upper,2000);assert.equal(national.exact,true);
 const clipped=reader.overview(35,25,36,26);
 assert.equal(clipped.lower,750);assert.equal(clipped.upper,1000);assert.equal(clipped.exact,false);
 assert.equal(reader.overview(38,27,38.5,28).upper,0);
 assert.equal(requests.length,beforeOverview);
 for(const points of [route,[...route].reverse()]){
  const plain=reader.corridor(points,0),all=[];let b;
  do{b=await plain.next();all.push(...b.results)}while(b.status==='partial');
  const expected=all.sort((a,b)=>a.along_geometry_m-b.along_geometry_m||a.geometry_offset_m-b.geometry_offset_m||(a.id<b.id?-1:a.id>b.id?1:0)).slice(0,50).map(x=>x.id);
  const ranked=reader.rankedCorridor(points,0);let result,steps=0;
  do{
   const before=requests.length;result=await ranked.next();steps++;
   assert.ok(result.requests<=4&&result.examined<=1000&&result.results.length<=50);
   assert.equal(requests.length-before,result.requests);
   assert.equal(result.ranking,result.status==='complete'?'first50':'provisional');
   assert.ok(steps<=10);
  }while(result.status==='partial');
  assert.equal(result.matched,1000);assert.equal(result.examined_total,1000);
  assert.deepEqual(Array.from(result.results,x=>x.id),expected);
  assert.equal((await ranked.next()).requests,0);
 }
 console.log('DISCOVERY RANKING PASS: forward/reverse global first50, bounded scan, zero-fetch exact and clipped overview');
 const retry=await reader.search('izmit');
 corrupt='/names/';await assert.rejects(retry.next(),/discovery_digest/);corrupt=null;
 missing='/names/';await assert.rejects(retry.next(),/discovery_http_404/);missing=null;
 const ac=new AbortController();ac.abort(Error('cancelled'));await assert.rejects(retry.next(ac.signal),/cancelled/);
 await collect(retry,750);
 const concurrent=await reader.search('izmit'),pending=concurrent.next();
 await assert.rejects(concurrent.next(),/discovery_cursor_busy/);
 assert.equal((await pending).results.length,50);
 console.log('DISCOVERY CURSOR PASS: independent pins, Turkish and emoji prefixes, exact bbox, bounded continuation, selection cross-check, transactional retry');
})().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>fs.rmSync(temp,{recursive:true,force:true}));
