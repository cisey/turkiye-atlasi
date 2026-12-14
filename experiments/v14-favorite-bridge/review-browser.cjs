const assert=require('node:assert/strict');
const {chromium,webkit}=require('playwright');
const base='http://127.0.0.1:8000/turkiye-atlasi/favorite-bridge/';
const OLD=['turkiye-atlasi:synthetic-favorites:v1','turkiye-atlasi:synthetic-favorites:v2'];
const KEY='turkiye-atlasi:synthetic-bridge-favorites:v1',BUNDLE='turkiye-atlasi:synthetic-bundle-favorites:v1';
(async()=>{
 for(const engine of [chromium,webkit]){
  const browser=await engine.launch();
  try{
   const ctx=await browser.newContext({viewport:{width:390,height:800}}),page=await ctx.newPage(),errors=[];
   page.on('pageerror',e=>errors.push(e.message));
   const doc=await (await ctx.request.get(base+'bridge.json')).json();
   const originals=[1,2].map(v=>JSON.stringify({format:'atlas-synthetic-favorites-v'+v,items:doc.entries.map(e=>e['v'+v])}));
   await page.goto(base+'review.html');
   const seed=()=>page.evaluate(({OLD,KEY,BUNDLE,originals})=>{OLD.forEach((k,i)=>localStorage.setItem(k,originals[i]));localStorage.removeItem(KEY);localStorage.setItem(BUNDLE,'untouched')},{OLD,KEY,BUNDLE,originals});
   const raw=()=>page.evaluate(keys=>keys.map(k=>localStorage.getItem(k)),[...OLD,KEY,BUNDLE]);
   const state=s=>page.locator('#status[data-state="'+s+'"]').waitFor();
   const inspect=async v=>{await page.locator('#v'+v).click();await state('review')};
   await seed();
   assert.equal(await page.locator('#status').getAttribute('data-state'),'idle');
   await inspect(1);assert.match(await page.locator('#status').textContent(),/5 doğrulanmış/);
   assert.match(await page.locator('#review').textContent(),/ilçe belirsiz/);
   await page.locator('#cancel').click();await state('cancelled');assert.deepEqual(await raw(),[...originals,null,'untouched']);
   await inspect(1);await page.locator('#confirm').click();await state('saved');
   const saved=(await raw())[2],items=JSON.parse(saved).items;
   assert.equal(items.length,5);assert.equal(new Set(items.map(x=>x.id)).size,5);
   assert.deepEqual(await raw(),[...originals,saved,'untouched']);
   await inspect(2);assert.match(await page.locator('#status').textContent(),/0 doğrulanmış/);assert.ok(await page.locator('#confirm').isHidden());
   assert.equal((await raw())[2],saved);
   // Target identity conflict is not silently overwritten.
   await page.evaluate(({KEY,saved})=>{const x=JSON.parse(saved);x.items[0].lat+=0.01;localStorage.setItem(KEY,JSON.stringify(x))},{KEY,saved});
   const conflict=(await raw())[2];await page.locator('#v2').click();await state('error');assert.equal((await raw())[2],conflict);
   await seed();
   // A stale target outside the selected source list also blocks the copy.
   await page.evaluate(({OLD,KEY,items})=>{
    const old=JSON.parse(localStorage.getItem(OLD[0]));old.items=old.items.filter(x=>x.name!==items[0].name);localStorage.setItem(OLD[0],JSON.stringify(old));
    localStorage.setItem(KEY,JSON.stringify({format:'atlas-synthetic-bridge-favorites-v1',items:[{...items[0],release:'0'.repeat(64)}]}));
   },{OLD,KEY,items});
   const staleTarget=await raw();await page.locator('#v1').click();await state('error');assert.deepEqual(await raw(),staleTarget);
   await seed();
   // Another tab holds a lock: refuse without queuing or writing.
   await inspect(1);
   const holder=await ctx.newPage();await holder.goto(base+'review.html');
   await holder.evaluate(key=>new Promise(resolve=>{
    navigator.locks.request(key,()=>new Promise(release=>{window.releaseTestLock=release;resolve()}));
   }),OLD[0]);
   await page.locator('#confirm').click();await state('error');assert.deepEqual(await raw(),[...originals,null,'untouched']);
   await holder.evaluate(()=>window.releaseTestLock());await holder.close();
   await inspect(1);await page.locator('#cancel').click();await state('cancelled');
   // Malformed or duplicate old snapshot cannot be silently discarded.
   await page.evaluate(k=>{const x=JSON.parse(localStorage.getItem(k));x.items.push(x.items[0]);localStorage.setItem(k,JSON.stringify(x))},OLD[0]);
   const malformed=await raw();await page.locator('#v1').click();await state('error');assert.deepEqual(await raw(),malformed);
   await seed();
   // A mapping response with altered bytes is rejected.
   await page.route('**/bridge.json',async route=>{const r=await route.fetch();await route.fulfill({status:200,body:(await r.text())+' '})});
   await page.locator('#v1').click();await state('error');assert.deepEqual(await raw(),[...originals,null,'untouched']);
   await page.unroute('**/bridge.json');
   // Storage write exception does not touch old or existing target data.
   await inspect(2);await page.evaluate(key=>{const real=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k===key)throw new DOMException('quota','QuotaExceededError');return real.call(this,k,v)}},KEY);
   await page.locator('#confirm').click();await state('error');assert.deepEqual(await raw(),[...originals,null,'untouched']);
   await page.reload();
   await inspect(1);
   const second=await ctx.newPage();await second.goto(base+'review.html');
   await second.evaluate(k=>localStorage.setItem(k,'changed elsewhere'),OLD[1]);
   await state('conflict');assert.ok(await page.locator('#confirm').isHidden());assert.equal((await raw())[2],null);await second.close();
   await seed();
   // Same-tab mutation does not dispatch storage event; raw CAS still rejects it.
   await inspect(1);await page.evaluate(k=>localStorage.setItem(k,'same tab change'),OLD[0]);
   await page.locator('#confirm').click();await state('error');assert.equal((await raw())[2],null);
   await seed();
   // Change the mapping only after review: confirmation rechecks the pin.
   await inspect(2);await page.route('**/bridge.json',r=>r.fulfill({status:404,body:'missing'}));
   await page.locator('#confirm').click();await state('error');assert.equal((await raw())[2],null);await page.unroute('**/bridge.json');
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   assert.deepEqual(errors,[]);
   console.log('FAVORITE BRIDGE HTTP PASS '+engine.name()+' review, copy, retain, dedup, stale, corrupt, quota, CAS, cancel, busy-lock, unrelated-target');
   await ctx.close();
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
