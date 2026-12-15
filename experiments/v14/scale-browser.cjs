const assert=require('node:assert/strict');
const {chromium,webkit}=require('playwright');
const base='http://127.0.0.1:8000/turkiye-atlasi/';
(async()=>{
 for(const engine of [chromium,webkit]){
  const browser=await engine.launch();
  try{
   for(const scenario of ['scale-balanced','scale-skewed']){
    const samples=[];
    for(const width of [360,390,430]){
     const ctx=await browser.newContext({viewport:{width,height:800}}),page=await ctx.newPage();
     const requests=[],bodies=[],errors=[];
     page.on('pageerror',e=>errors.push(e.message));
     page.on('request',r=>{if(r.url().includes('/scale-preview-data/'))requests.push(r.url())});
     page.on('response',r=>{if(r.url().includes('/scale-preview-data/'))bodies.push(r.body().then(b=>b.length))});
     const started=Date.now();
     await page.goto(base+scenario+'/scale-demo.html');
     await page.locator('#state[data-status=ready]').waitFor();
     const elapsed=Date.now()-started,bytes=(await Promise.all(bodies)).reduce((a,b)=>a+b,0);
     assert.equal(requests.length,3);
     assert.ok(bytes<=512*1024);
     assert.ok(await page.locator('#total').textContent().then(s=>s.includes('200000 sentetik kayıt')));
     assert.equal(await page.locator('#cards article').count(),50);
     assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
     const id=await page.locator('#cards article').first().getAttribute('data-id');
     await page.locator('#cards article button').first().click();
     const before=requests.length;
     await page.locator('#resolve').click();
     await page.waitForFunction(()=>document.querySelector('#lookup-state').textContent.startsWith('Doğrulandı:'));
     assert.equal(requests.length-before,3);
     assert.equal(await page.locator('#lookup').inputValue(),id);
     const beforePage=requests.length;
     await page.locator('#next').click();
     assert.equal(requests.length,beforePage);
     assert.ok(await page.locator('#cards article').count()<=50);
     assert.notEqual(await page.locator('#cards article').first().getAttribute('data-id'),id);
     await page.route('**/scale-preview-data/releases/**/data/**',r=>r.fulfill({status:200,body:'{}',contentType:'application/json'}));
     await page.locator('#retry').click();
     await page.locator('#state[data-status=error]').waitFor();
     assert.equal(await page.locator('#cards article').count(),0);
     assert.deepEqual(errors,[]);
     samples.push({width,first_view_ms:elapsed,first_view_bytes:bytes,first_view_requests:3,warm_identity_requests:3});
     await ctx.close();
    }
    console.log('SCALE_BROWSER '+JSON.stringify({engine:engine.name(),scenario,samples,median_ms:samples.map(x=>x.first_view_ms).sort((a,b)=>a-b)[1],worst_ms:Math.max(...samples.map(x=>x.first_view_ms))}));
   }
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
