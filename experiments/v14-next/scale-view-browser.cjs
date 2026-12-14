const assert=require('node:assert/strict');
const {chromium,webkit}=require('playwright');
const base='http://127.0.0.1:8000/turkiye-atlasi/scale-spatial/scale-demo.html';
(async()=>{
 for(const engine of [chromium,webkit]){
  const browser=await engine.launch();
  try{
   const page=await browser.newPage({viewport:{width:390,height:800}}),requests=[],errors=[];
   page.on('request',r=>{if(r.url().includes('/scale-preview-data/'))requests.push(r.url())});
   page.on('pageerror',e=>errors.push(e.message));
   await page.goto(base);
   await page.locator('#state[data-status=ready]').waitFor();
   assert.equal(requests.length,3);
   assert.equal(await page.locator('#cards article').count(),50);
   const circles=()=>page.locator('#point-view circle').evaluateAll(nodes=>nodes.map(n=>Number(n.dataset.count)));
   const sum=a=>a.reduce((s,n)=>s+n,0);
   const all=await circles();assert.ok(all.length>1&&all.length<=64);assert.equal(sum(all),250);
   await page.locator('#view-bounds').selectOption('north');
   const subset=await circles();assert.ok(sum(subset)>0&&sum(subset)<250);
   await page.locator('#view-bounds').selectOption('all');
   const name=await page.locator('#cards article h2').first().textContent();
   await page.locator('#page-search').fill(name.toUpperCase().replace('Ö','O').replace('Ç','C'));
   assert.ok(await page.locator('#cards article').count()>0);
   assert.equal(await page.locator('#cards article h2').first().textContent(),name);
   await page.locator('#page-search').fill('no-match-99999999');
   assert.equal(await page.locator('#cards article').count(),0);assert.equal(sum(await circles()),0);
   assert.equal(await page.locator('#next').isDisabled(),true);
   assert.equal(requests.length,3);
   await page.locator('#page-search').fill('');
   assert.equal(await page.locator('#cards article').count(),50);
   assert.equal(sum(await circles()),250);
   assert.equal(requests.length,3);
   await page.locator('#province').selectOption('54');await page.locator('#state[data-status=ready]').waitFor();
   assert.equal(await page.locator('#page-search').inputValue(),'');
   assert.equal(requests.length,5);
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   assert.deepEqual(errors,[]);
   console.log('SCALE_VIEW_BROWSER PASS '+engine.name()+' clusters='+all.length+' subset='+sum(subset));
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
