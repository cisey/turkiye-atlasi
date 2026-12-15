const assert=require('node:assert/strict');
const {performance}=require('node:perf_hooks');
const {chromium,webkit}=require('playwright');
const base='http://127.0.0.1:8000/turkiye-atlasi/';
const pid=n=>'synthetic:place:'+n.toString(16).padStart(32,'0');
(async()=>{
 for(const engine of [chromium,webkit]){
  const browser=await engine.launch();
  try{
   for(const scenario of ['balanced','skewed']){
    const ctx=await browser.newContext({viewport:{width:390,height:800}}),page=await ctx.newPage();
    try{
     const requests=[],errors=[];
     let measuring=null;
     page.on('pageerror',e=>errors.push(e.message));
     page.on('request',r=>{if(r.url().includes('/scale-v4-data/'))requests.push(r.url())});
     // Only measure the three lookup responses. Attach rejection handling
     // immediately; a closed context must never create an unhandled promise.
     page.on('response',r=>{
      if(measuring&&r.url().includes('/scale-v4-data/')){
       measuring.push(r.body().then(b=>({bytes:b.length}),error=>({error})));
      }
     });
     await page.goto(base+'v4-'+scenario+'/index.html');
     await page.evaluate(async()=>{window.reader=await AtlasScaleReaderV4.open()});
     assert.equal(await page.evaluate(()=>reader.index.count),200000);
     assert.equal(requests.length,1);
     const samples=[];let lastProvince=null;
     for(const n of [1,100000,200000]){
      const start=requests.length,t=performance.now();
      const bodies=[];measuring=bodies;
      const hit=await page.evaluate(id=>reader.resolve(id),pid(n));
      const ms=Math.round(performance.now()-t);
      assert.equal(hit.record.id,pid(n));
      assert.equal(hit.record.name,'Sentetik Ölçek '+n);
      const selected=requests.slice(start);
      const expected=lastProvince===hit.record.province_code?3:4;
      assert.equal(selected.length,expected);
      assert.equal(selected.filter(u=>u.includes('/provinces/')).length,expected-3);
      assert.ok(selected[0].endsWith('/index.json')&&selected[1].includes('/identity/')&&selected.at(-1).includes('/data/'));
      lastProvince=hit.record.province_code;
      measuring=null;
      assert.equal(bodies.length,expected,'measured response count');
      const measured=await Promise.all(bodies);
      for(const m of measured)if(m.error)throw m.error;
      const bytes=measured.reduce((s,m)=>s+m.bytes,0);
      assert.ok(bytes<=4*256*1024);
      samples.push({id:n,ms,bytes,requests:selected.length});
     }
     // Listing still uses the independent V3 province/data descriptors.
     const before=requests.length;
     const listed=await page.evaluate(async()=>{
      const d=await reader.province('41'),g=d.groups[0];
      return reader.page('41',g.kind,g.district,0);
     });
     assert.equal(requests.length-before,lastProvince==='41'?1:2);assert.ok(listed.records.length<=250);
     const warm=requests.length;
     assert.equal(await page.evaluate(id=>reader.resolve(id).then(x=>x.record.id),listed.records[0].id),listed.records[0].id);
     assert.equal(requests.length-warm,3);
     // A corrupt target must fail closed even when the identity shard is intact.
     const route='**/scale-v4-data/releases/**/data/**';
     await page.route(route,r=>r.fulfill({status:200,body:'{}',contentType:'application/json'}));
     const bad=await page.evaluate(id=>reader.resolve(id).then(()=>null,e=>e.message),pid(1));
     assert.equal(bad,'part_digest');
     await page.unroute(route);
     assert.equal(await page.evaluate(id=>reader.resolve(id),pid(999999)),null);
     assert.deepEqual(errors,[]);
     console.log('SCALE_V4_HTTP '+JSON.stringify({engine:engine.name(),scenario,records:200000,samples,warm_requests:3,corrupt_target_rejected:true}));
    }finally{await ctx.close()}
   }
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
