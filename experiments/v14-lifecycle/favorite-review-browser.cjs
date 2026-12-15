const assert=require('node:assert/strict');
const {chromium,webkit}=require('playwright');
const url='http://127.0.0.1:8000/turkiye-atlasi/lifecycle/favorite-review.html';
const key='turkiye-atlasi:synthetic-lifecycle-review:v1';
const id=n=>'synthetic:place:'+n.toString(16).padStart(32,'0');
(async()=>{
 for(const engine of [chromium,webkit]){
  const browser=await engine.launch();
  try{
   const ctx=await browser.newContext({viewport:{width:390,height:800}}),page=await ctx.newPage();
   const errors=[];page.on('pageerror',e=>errors.push(e.message));
   await page.goto(url);await page.waitForFunction(()=>!document.querySelector('#seed').disabled);
   await page.evaluate(()=>{localStorage.setItem('turkiye-atlasi:synthetic-favorites:v1','legacy-v1');localStorage.setItem('turkiye-atlasi:synthetic-favorites:v2','legacy-v2')});
   await page.locator('#seed').click();await page.locator('#favorites article').first().waitFor();
   const raw=()=>page.evaluate(k=>localStorage.getItem(k),key),original=await raw();
   const inspect=async(n,state)=>{
    await page.locator('article[data-id="'+(typeof n==='number'?id(n):n)+'"] button').click();
    await page.locator('#review[data-status="'+state+'"]:visible').waitFor();
   };
   await inspect(1,'redirect_review');assert.equal(await raw(),original);
   await page.locator('#cancel-review').click();assert.equal(await raw(),original);
   await inspect(4,'redirect_retired');assert.equal(await page.locator('#confirm-review').count(),0);
   await inspect(6,'tombstone');assert.equal(await page.locator('#confirm-review').count(),0);
   await inspect(7,'active');await inspect('synthetic:place:'+'f'.repeat(32),'unknown');
   assert.equal(await raw(),original);
   // Failed verification must preserve the saved list.
   await page.route('**/lifecycle-preview-data/releases/**',r=>r.fulfill({status:404,body:'missing'}));
   await page.locator('article[data-id="'+id(1)+'"] button').click();
   await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('Kimlik doğrulanamadı'));
   assert.equal(await raw(),original);await page.unroute('**/lifecycle-preview-data/releases/**');
   await inspect(1,'redirect_review');
   // No write when another tab changes the snapshot during review.
   const other=await ctx.newPage();await other.goto(url);
   await other.evaluate(k=>{const x=JSON.parse(localStorage.getItem(k));x.items.reverse();localStorage.setItem(k,JSON.stringify(x))},key);
   await page.waitForFunction(()=>document.querySelector('#review').hidden);
   const changed=await raw();assert.notEqual(changed,original);
   await inspect(1,'redirect_review');
   // Inject storage failure; no active list changes.
   await page.evaluate(k=>{const write=Storage.prototype.setItem;Storage.prototype.setItem=function(name,value){if(name===k)throw Error('quota');return write.call(this,name,value)}},key);
   await page.locator('#confirm-review').click();
   await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('Güncelleme yapılmadı'));
   assert.equal(await raw(),changed);
   await page.reload();await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('hazır'));
   await inspect(1,'redirect_review');await page.locator('#confirm-review').click();
   await page.locator('article[data-id="'+id(3)+'"]').waitFor();
   const accepted=await raw();assert.equal(JSON.parse(accepted).items.length,6);
   assert.equal(JSON.parse(accepted).items.some(x=>x.id===id(1)),false);
   await inspect(2,'redirect_review');await page.locator('#confirm-review').click();
   await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('zaten favorilerde'));
   assert.equal(await raw(),accepted);
   await page.reload();await page.locator('article[data-id="'+id(3)+'"]').waitFor();
   assert.equal(await raw(),accepted);assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   assert.deepEqual(await page.evaluate(()=>[localStorage.getItem('turkiye-atlasi:synthetic-favorites:v1'),localStorage.getItem('turkiye-atlasi:synthetic-favorites:v2')]),['legacy-v1','legacy-v2']);
   assert.deepEqual(errors,[]);await ctx.close();
   console.log('LIFECYCLE FAVORITE REVIEW PASS '+engine.name());
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
