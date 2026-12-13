const {chromium,webkit}=require('playwright');
const assert=require('node:assert/strict');
const base='http://127.0.0.1:8000/turkiye-atlasi/';
(async()=>{
for(const engine of [chromium,webkit]){
 const browser=await engine.launch();
 try{
  for(const width of [360,390,430,768,1440])for(const colorScheme of ['light','dark']){
   const page=await browser.newPage({viewport:{width,height:800},colorScheme});
   const errors=[],requests=[];
   page.on('pageerror',e=>errors.push(e.message));
   page.on('request',r=>{if(r.url().includes('/preview-data/'))requests.push(r.url())});
   await page.goto(base+'kesfet.html');
   await page.locator('.explore-card').waitFor();
   assert.equal(await page.locator('.explore-card').count(),1);
   assert.equal(requests.length,2,'index + selected package only');
   assert.equal(await page.locator('.map-pin').count(),1);
   await page.locator('.map-card-button').click();
   assert.equal(await page.locator('.map-pin[aria-pressed=true]').count(),1);
   assert.equal(await page.locator('.explore-card[data-selected=true]').count(),1);
   await page.locator('#map-toggle').click();
   assert.equal(await page.locator('#map-body').isVisible(),false);
   await page.locator('.map-card-button').click();
   assert.equal(await page.locator('#map-body').isVisible(),true);
   assert.ok(requests[1].endsWith('/iller/41/gezi.json'));
   await page.locator('[data-kind=lezzet]').click();
   await page.waitForFunction(()=>document.querySelector('#explore-state').textContent.includes('örnek veri yok'));
   assert.equal(requests.length,2,'empty type must not fetch');
   assert.equal(await page.locator('.map-pin').count(),0);
   await page.locator('#explore-province').selectOption('54');
   await page.locator('.explore-card').waitFor();
   assert.equal(await page.locator('.explore-card').count(),1);
   await page.locator('[data-kind=sarj]').click();
   await page.waitForFunction(()=>document.querySelectorAll('.explore-card').length===2);
   assert.equal(await page.locator('.map-pin').count(),1,'coincident stations grouped without deduplication');
   assert.equal(await page.locator('.map-pin').textContent(),'2');
   await page.locator('.map-pin').click();
   assert.equal(await page.locator('#map-selection button').count(),2);
   await page.locator('#map-selection button').last().click();
   assert.equal(await page.locator('.explore-card[data-selected=true]').count(),1);
   await page.locator('#explore-query').fill('Şarj A');
   assert.equal(await page.locator('.explore-card').count(),1);
   assert.equal(await page.locator('.map-pin').textContent(),'●');
   await page.locator('#explore-query').fill('olmayan');
   assert.equal(await page.locator('.explore-card').count(),0);
   assert.equal(await page.locator('.map-pin').count(),0);
   await page.locator('#explore-query').fill('');
   await page.locator('#explore-district').selectOption('demo-54-adapazari');
   assert.equal(await page.locator('.explore-card').count(),2);
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   assert.deepEqual(errors,[]);
   await page.close();
   console.log('DISCOVERY',engine.name(),width,colorScheme,'PASS');
  }
  const page=await browser.newPage();
  await page.route('**/iller/41/gezi.json',r=>r.fulfill({contentType:'application/json',body:'{}'}));
  await page.goto(base+'kesfet.html');
  await page.waitForFunction(()=>document.querySelector('#explore-state').dataset.error==='true');
  assert.equal(await page.locator('.explore-card').count(),0);
  assert.match(await page.locator('#explore-state').textContent(),/package_digest/);
  assert.equal(await page.locator('.map-pin').count(),0);
  await page.unroute('**/iller/41/gezi.json');
  await page.locator('#explore-retry').click();
  await page.locator('.explore-card').waitFor();
  await page.goto(base+'kesfet-demo.html?il=54&tur=sarj');
  await page.waitForFunction(()=>document.querySelectorAll('.explore-card').length===2);
  assert.equal(await page.locator('.map-pin').textContent(),'2');
  console.log('DIGEST-RETRY-STANDALONE',engine.name(),'PASS');
  await page.close();
 }finally{await browser.close()}
}
})().catch(e=>{console.error(e);process.exitCode=1});
