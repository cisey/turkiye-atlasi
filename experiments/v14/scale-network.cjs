const assert=require('node:assert/strict');
const {performance}=require('node:perf_hooks');
const {chromium,webkit}=require('playwright');
const base='http://127.0.0.1:8000/turkiye-atlasi/';
const dataRequest=r=>r.url().includes('/scale-preview-data/');
async function ready(page){await page.locator('#state[data-status=ready]').waitFor()}
async function samples(engine,browser,scenario){
 const result=[];
 for(let repeat=0;repeat<3;repeat++){
  const context=await browser.newContext({viewport:{width:390,height:800},serviceWorkers:'block'});
  try{
   const page=await context.newPage(),requests=[],bodies=[];
   if(engine===chromium){
    const cdp=await context.newCDPSession(page);
    await cdp.send('Network.enable');
    await cdp.send('Network.setCacheDisabled',{cacheDisabled:true});
    await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:150,downloadThroughput:200000,uploadThroughput:93750});
    await cdp.send('Emulation.setCPUThrottlingRate',{rate:4});
   }
   page.on('request',r=>{if(dataRequest(r))requests.push(r.url())});
   page.on('response',r=>{if(dataRequest(r))bodies.push(r.body().then(b=>b.length))});
   const start=performance.now();
   await page.goto(base+scenario+'/scale-demo.html');await ready(page);
   const ms=Math.round(performance.now()-start),bytes=(await Promise.all(bodies)).reduce((a,b)=>a+b,0);
   assert.equal(requests.length,3);assert.ok(bytes<=512*1024);
   assert.equal(await page.locator('#cards article').count(),50);
   result.push({repeat:repeat+1,ms,bytes,requests:requests.length});
  }finally{await context.close()}
 }
 const sorted=result.map(r=>r.ms).sort((a,b)=>a-b);
 console.log('SCALE_REPEAT '+JSON.stringify({engine:engine.name(),scenario,profile:engine===chromium?'150ms latency, 1.6Mbps down, 0.75Mbps up, CPU 4x slowdown, cache disabled':'local HTTP, fresh context, no CPU/network throttle',width:390,samples:result,median_ms:sorted[1],worst_ms:sorted[2]}));
}
async function paging(browser){
 const context=await browser.newContext({viewport:{width:390,height:800}});
 try{
  const page=await context.newPage(),requests=[];
  page.on('request',r=>{if(dataRequest(r))requests.push(r.url())});
  await page.goto(base+'scale-skewed/scale-demo.html');await ready(page);
  const first=await page.locator('#cards article').first().getAttribute('data-id');
  const initial=requests.length;
  for(let i=0;i<4;i++){
   await page.locator('#next').click();
   assert.equal(requests.length,initial);
   assert.equal(await page.locator('#cards article').count(),50);
  }
  assert.match(await page.locator('#summary').textContent(),/^201–250 /);
  const lastLocal=await page.locator('#cards article').first().getAttribute('data-id');
  await page.locator('#next').click();await ready(page);
  assert.equal(requests.length,initial+1);
  assert.match(await page.locator('#summary').textContent(),/^251–300 /);
  assert.notEqual(await page.locator('#cards article').first().getAttribute('data-id'),lastLocal);
  await page.locator('#prev').click();await ready(page);
  assert.equal(requests.length,initial+2);
  assert.equal(await page.locator('#cards article').first().getAttribute('data-id'),lastLocal);
  for(let i=0;i<4;i++)await page.locator('#prev').click();
  assert.equal(requests.length,initial+2);
  assert.equal(await page.locator('#cards article').first().getAttribute('data-id'),first);
  assert.equal(await page.locator('#prev').isDisabled(),true);
  // Different province: one directory and one page, never the entire country.
  await page.locator('#province').selectOption('54');await ready(page);
  assert.equal(requests.length,initial+4);
  assert.ok(await page.locator('#cards article').count()<=50);
  assert.ok(await page.locator('#cards article small').first().textContent().then(s=>s.includes('demo-54-')));
  console.log('SCALE_PAGING PASS');
 }finally{await context.close()}
}
(async()=>{
 for(const engine of [chromium,webkit]){
  const browser=await engine.launch();
  try{
   await paging(browser);
   for(const scenario of ['scale-balanced','scale-skewed'])await samples(engine,browser,scenario);
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
