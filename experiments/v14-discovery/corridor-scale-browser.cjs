const assert=require('node:assert/strict');
const {chromium,webkit}=require('playwright');
const url='http://127.0.0.1:8000/turkiye-atlasi/discovery-scale/discovery-demo.html';
(async()=>{
 for(const engine of [chromium,webkit]){
  const browser=await engine.launch();
  try{
   const ctx=await browser.newContext({viewport:{width:390,height:800}}),page=await ctx.newPage();
   const requests=[],errors=[];let measured=null;
   page.on('pageerror',e=>errors.push(e.message));
   page.on('request',r=>{if(r.url().includes('/discovery-preview-data/'))requests.push(r.url())});
   page.on('response',r=>{if(measured&&r.url().includes('/discovery-preview-data/'))measured.push(Number(r.headers()['content-length']))});
   await page.goto(url);await page.locator('#status[data-status=ready]').waitFor();
   const cards=page.locator('#results article'),seen=new Set(),samples=[];
   await page.locator('#route-preset').selectOption('dense');await page.locator('#width').fill('0');
   for(let i=0;i<6;i++){
    const before=requests.length,start=Date.now();measured=[];
    await page.locator(i===0?'#corridor':'#next').click();
    await page.locator('#status[data-status=partial]').waitFor();
    const ids=await cards.evaluateAll(ns=>ns.map(n=>n.dataset.id));
    assert.equal(ids.length,50);
    for(const id of ids){assert.ok(!seen.has(id));seen.add(id)}
    const count=requests.length-before,bytes=measured.reduce((a,b)=>a+b,0);measured=null;
    assert.ok(count<=4&&Number.isFinite(bytes)&&bytes<=1024*1024);
    samples.push({ms:Date.now()-start,requests:count,bytes});
   }
   assert.equal(seen.size,300);
   assert.ok(requests.filter(u=>u.includes('/cells/')).every(u=>u.includes('/cells/05-05/')));
   await cards.first().getByRole('button',{name:'Kaydı doğrula'}).click();
   await page.locator('#detail[data-status=verified]').waitFor();
   // Dense cell but zero matching records in this scan: partial, not complete.
   const miss=await page.evaluate(async()=>{
    const r=await AtlasDiscoveryReader.open(undefined,ATLAS_DISCOVERY_FIXTURE);
    const c=r.corridor([{lat:40.5,lon:30.5},{lat:40.6,lon:30.6}],0);
    const b=await c.next();
    return {status:b.status,requests:b.requests,examined:b.examined,results:b.results.length};
   });
   const ranking=await page.evaluate(async()=>{
    const r=await AtlasDiscoveryReader.open(undefined,ATLAS_DISCOVERY_FIXTURE);
    const overview=r.overview(35,25,43,46);
    const c=r.rankedCorridor([{lat:40,lon:29.9},{lat:40,lon:30.1}],0);
    const b=await c.next();
    return {status:b.status,ranking:b.ranking,matched:b.matched,requests:b.requests,examined:b.examined,results:b.results.length,lower:overview.lower,upper:overview.upper};
   });
   assert.equal(ranking.status,'partial');assert.equal(ranking.ranking,'provisional');
   assert.equal(ranking.matched,750);assert.equal(ranking.requests,4);assert.equal(ranking.results,50);
   assert.equal(ranking.lower,200000);assert.equal(ranking.upper,200000);
   console.log('RANKING SCALE '+JSON.stringify({engine:engine.name(),...ranking}));
   assert.equal(miss.status,'partial');assert.equal(miss.results,0);assert.equal(miss.requests,4);assert.equal(miss.examined,750);
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   assert.deepEqual(errors,[]);
   console.log('CORRIDOR SCALE '+JSON.stringify({engine:engine.name(),records:200000,unique_candidates:seen.size,batches:samples,miss}));
   await ctx.close();
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
