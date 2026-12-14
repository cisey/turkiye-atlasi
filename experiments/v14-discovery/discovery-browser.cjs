const assert=require('node:assert/strict');
const {chromium,webkit}=require('playwright');
const segmented=process.argv.includes('--segmented');
const url='http://127.0.0.1:8000/turkiye-atlasi/'+(segmented?'discovery-segmented':'discovery')+'/discovery-demo.html';
(async()=>{
 for(const engine of [chromium,webkit]){
  const browser=await engine.launch();
  try{
   const ctx=await browser.newContext({viewport:{width:390,height:800}}),page=await ctx.newPage(),errors=[],requests=[];
   page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(r.url().includes('/discovery-preview-data/'))requests.push(r.url())});
   const status=page.locator('#status'),cards=page.locator('#results article');
   const state=s=>page.locator('#status[data-status="'+s+'"]').waitFor();
   async function search(query){await page.locator('#query').fill(query);await page.locator('#search').click()}
   async function readBatch(){
    await page.waitForFunction(()=>['partial','complete'].includes(document.querySelector('#status').dataset.status));
    return cards.evaluateAll(ns=>ns.map(n=>n.dataset.id));
   }
   await page.goto(url);await state('ready');
   const begin=requests.length;await search('İZMİT');await state('partial');
   const first=await readBatch();assert.equal(first.length,50);assert.ok(requests.length-begin<=4);
   assert.match(await status.textContent(),/henüz tamamlanmadı/);
   await cards.first().getByRole('button',{name:'Kaydı doğrula'}).click();
   await page.locator('#detail[data-status=verified]').waitFor();
   assert.match(await page.locator('#detail').textContent(),new RegExp(first[0]));
   const seen=new Set(first);
   for(let i=0;i<20;i++){
    if(await page.locator('#next').isDisabled())break;
    const before=requests.length;
    await page.locator('#next').click();const batch=await readBatch();
    assert.ok(batch.length<=50&&requests.length-before<=4);
    for(const id of batch){assert.ok(!seen.has(id));seen.add(id)}
   }
   await state('complete');assert.equal(seen.size,750);
   await search('bulunmayan');await state('complete');assert.equal(await cards.count(),0);
   await page.locator('#preset').selectOption('43,46,43,46');await page.locator('#bbox').click();await state('partial');
   assert.equal(await cards.count(),50);
   assert.equal(await page.locator('#map circle').evaluateAll(ns=>ns.reduce((s,n)=>s+Number(n.dataset.count),0)),50);
   assert.ok(await page.locator('#plot').isVisible());
   assert.match(await page.locator('#overview-summary').textContent(),/0–750/);
   assert.equal(await page.locator('#overview-map rect').evaluateAll(ns=>ns.reduce((s,n)=>s+Number(n.dataset.count),0)),750);
   await page.locator('#width').fill('0');
   const routeBegin=requests.length;
   await page.locator('#corridor').click();await state('partial');
   assert.equal(await cards.count(),50);assert.ok(requests.length-routeBegin<=4);
   assert.ok(await page.locator('#map polyline').isVisible());
   assert.ok(await cards.evaluateAll(ns=>ns.every(n=>Number(n.dataset.offset)<=1e-6)));
   assert.match(await cards.first().textContent(),/Sürüş sapması ve erişim doğrulanmadı/);
   await cards.first().getByRole('button',{name:'Kaydı doğrula'}).click();
   await page.locator('#detail[data-status=verified]').waitFor();
   assert.match(await page.locator('#detail').textContent(),/Çizgiye yaklaşık uzaklık/);
   await page.locator('#ranked').click();await state('partial');
   assert.match(await status.textContent(),/Geçici ilk 50/);
   assert.equal(await cards.count(),50);
   for(let i=0;i<12 && !(await page.locator('#next').isDisabled());i++){
    const before=requests.length;
    await page.locator('#next').click();await readBatch();
    assert.ok(requests.length-before<=4);
   }
   await state('complete');
   assert.match(await status.textContent(),/Eşleşen 1000/);
   assert.equal(await cards.count(),50);
   const along=await cards.evaluateAll(ns=>ns.map(n=>Number(n.dataset.along)));
   assert.ok(along.every((n,i)=>i===0||n>=along[i-1]));
   await page.locator('#route-preset').selectOption('empty');await page.locator('#corridor').click();await state('complete');
   assert.equal(await cards.count(),0);
   console.log('CORRIDOR MOBILE PASS '+engine.name());
   if(segmented){
    assert.ok(requests.some(u=>u.includes('/directories/')));
    const block='**/discovery-preview-data/releases/**/directories/*.json';
    await page.route(block,r=>r.fulfill({status:404,body:'missing'}));
    await search('izmit');await state('error');assert.equal(await cards.count(),0);
    await page.unroute(block);await page.locator('#next').click();await state('partial');
    assert.equal(await cards.count(),50);
    await page.route(block,r=>r.fulfill({status:200,contentType:'application/json',body:'{}'}));
    await search('izmit');await state('error');assert.equal(await cards.count(),0);
    await page.unroute(block);await page.locator('#next').click();await state('partial');
    assert.equal(await cards.count(),50);
    console.log('SEGMENTED DISCOVERY HTTP PASS '+engine.name());
   }
   // Fault leaves the cursor retryable, not falsely complete.
   const route='**/discovery-preview-data/releases/**';
   await page.route(route,r=>r.fulfill({status:404,body:'missing'}));
   await search('şarj');await state('error');assert.equal(await cards.count(),0);
   await page.unroute(route);await page.locator('#next').click();await state('partial');assert.equal(await cards.count(),50);
   // Block an old request until a newer query has already completed.
   let unblock,arrive;const gate=new Promise(r=>unblock=r),arrived=new Promise(r=>arrive=r);
   await page.route(route,async r=>{arrive();await gate;try{await r.continue()}catch{}});
   await search('izmit');await arrived;await page.locator('#cancel').click();await state('cancelled');
   unblock();await page.unroute(route);await search('bulunmayan');await state('complete');
   assert.equal(await cards.count(),0);assert.equal(await page.locator('#plot').isVisible(),false);
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   assert.deepEqual(errors,[]);await ctx.close();
   console.log('DISCOVERY MOBILE PASS '+engine.name()+' 750 name matches, bounded batches, viewport, verification, failure and cancel');
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
