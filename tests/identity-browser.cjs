const {chromium,webkit}=require('playwright');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const base='http://127.0.0.1:8000/turkiye-atlasi/';
const key='turkiye-atlasi:synthetic-favorites:v1';
const canonical=x=>Array.isArray(x)?'['+x.map(canonical).join(',')+']':x!==null&&typeof x==='object'?'{'+Object.keys(x).sort().map(k=>JSON.stringify(k)+':'+canonical(x[k])).join(',')+'}':JSON.stringify(x);
function rehash(x){delete x.release;x.release=createHash('sha256').update(canonical(x)+'\n').digest('hex');return x}
(async()=>{
 for(const engine of [chromium,webkit]){
  const browser=await engine.launch();
  try{
   const ctx=await browser.newContext(),page=await ctx.newPage();
   await page.goto(base+'kesfet.html?il=54&tur=sarj');
   await page.waitForFunction(()=>document.querySelectorAll('.favorite-toggle').length===2);
   // Two independent pages in one origin; cooperating Web Locks writers serialize.
   const other=await ctx.newPage();await other.goto(base+'kesfet.html?il=54&tur=sarj');
   await other.waitForFunction(()=>document.querySelectorAll('.favorite-toggle').length===2);
   const locks=await page.evaluate(()=>!!navigator.locks?.request);
   await Promise.all([page.locator('.favorite-toggle').first().click(),other.locator('.favorite-toggle').last().click()]);
   await page.waitForFunction(k=>JSON.parse(localStorage.getItem(k))?.items.length===2,key);
   if(locks)console.log('WEB LOCKS',engine.name(),'PASS');
   const saved=await page.evaluate(k=>JSON.parse(localStorage.getItem(k)),key);
   await other.close();
   // A valid-shaped stale favorite must not select or mark the wrong record.
   const wrong={...saved.items[0],name:'Sentetik Yanlış',release:'0'.repeat(64)};
   await page.evaluate(({key,saved,wrong})=>localStorage.setItem(key,JSON.stringify({...saved,items:[wrong,saved.items[1]]})),{key,saved,wrong});
   await page.goto(base+'kesfet.html?il=54&tur=sarj&favori='+wrong.id);
   await page.waitForFunction(()=>document.querySelector('#favorite-feedback').textContent.includes('doğrulanamadı'));
   assert.equal(await page.locator('.explore-card[data-selected=true]').count(),0);
   assert.equal(await page.locator('.favorite-toggle[aria-pressed=true]').count(),1);
   // One invalid item: show two valid entries, preserve exact raw backup on repair.
   const raw=JSON.stringify({...saved,items:[...saved.items,null]});
   await page.evaluate(({key,raw})=>localStorage.setItem(key,raw),{key,raw});
   await page.goto(base+'favoriler.html');await page.waitForFunction(()=>document.querySelectorAll('.favorite-card').length===2);
   assert.equal(await page.locator('#favorites-reset').isVisible(),true);
   page.once('dialog',d=>d.accept());await page.locator('#favorites-reset').click();
   await page.waitForFunction(()=>document.querySelector('#favorites-reset').hidden);
   assert.equal(await page.evaluate(k=>localStorage.getItem(k+':corrupt-backup'),key),raw);
   assert.equal(await page.locator('.favorite-card').count(),2);
   // A second distinct repair must not overwrite the first backup.
   const raw2=JSON.stringify({...saved,items:[...saved.items,{id:'invalid'}]});
   await page.evaluate(({key,raw2})=>localStorage.setItem(key,raw2),{key,raw2});
   await page.reload();await page.locator('#favorites-reset').waitFor();
   page.once('dialog',d=>d.accept());await page.locator('#favorites-reset').click();
   await page.waitForFunction(()=>document.querySelector('#favorites-reset').hidden);
   assert.equal(await page.evaluate(k=>localStorage.getItem(k+':corrupt-backup'),key),raw);
   assert.equal(await page.evaluate(k=>localStorage.getItem(k+':corrupt-backup:2'),key),raw2);
   assert.equal(await page.locator('.favorite-card').count(),2);
   // Fill the final backup, then require explicit removal before another repair.
   const raw3=JSON.stringify({...saved,items:[...saved.items,123]});
   await page.evaluate(({key,raw3})=>localStorage.setItem(key+':corrupt-backup:3',raw3),{key,raw3});
   const raw4=JSON.stringify({...saved,items:[...saved.items,false]});
   await page.evaluate(({key,raw4})=>localStorage.setItem(key,raw4),{key,raw4});
   await page.reload();await page.locator('#favorites-reset').waitFor();
   page.once('dialog',d=>d.accept());await page.locator('#favorites-reset').click();
   await page.waitForFunction(()=>document.querySelector('#favorites-status').textContent.includes('yuvası dolu'));
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),key),raw4);
   assert.equal(await page.locator('[data-backup-export]').count(),3);
   page.once('dialog',d=>d.accept());await page.locator('[data-backup-delete="3"]').click();
   await page.waitForFunction(k=>localStorage.getItem(k+':corrupt-backup:3')===null,key);
   page.once('dialog',d=>d.accept());await page.locator('#favorites-reset').click();
   await page.waitForFunction(()=>document.querySelector('#favorites-reset').hidden);
   assert.equal(await page.evaluate(k=>localStorage.getItem(k+':corrupt-backup:3'),key),raw4);
   assert.equal(await page.locator('.favorite-card').count(),2);
   // Retry reads a fresh index but retains requested favorite.
   let indexes=0;
   await page.route('**/preview-data/index.json',async r=>{indexes++;await r.continue()});
   await page.route('**/iller/54/sarj.json',r=>r.fulfill({status:404,body:'missing'}));
   await page.goto(base+'kesfet.html?il=54&tur=sarj&favori='+saved.items[0].id);
   await page.waitForFunction(()=>document.querySelector('#explore-state').dataset.error==='true');
   await page.unroute('**/iller/54/sarj.json');await page.locator('#explore-retry').click();
   await page.locator('.explore-card[data-selected=true]').waitFor();
   assert.equal(indexes,1);
   assert.equal(await page.locator('.explore-card[data-selected=true]').getAttribute('data-record-id'),saved.items[0].id);
   // Across full-page navigation a stale index must recover only into a fresh, verified release.
   await page.unroute('**/preview-data/index.json');
   const oldIndex=await page.evaluate(()=>JSON.parse(sessionStorage.getItem('turkiye-atlasi:synthetic-index:v3:'+new URL('./preview-data/',location.href).href)));
   const nextIndex=rehash({...oldIndex,quarantine:{groups:1,rows:2}});
   let newRequests=0;
   await page.route('**/preview-data/index.json',r=>{newRequests++;return r.fulfill({json:nextIndex})});
   await page.route('**/preview-data/releases/**',async r=>{
    const url=r.request().url();
    if(url.includes('/'+oldIndex.release+'/'))return r.fulfill({status:404,body:'removed'});
    if(url.includes('/'+nextIndex.release+'/'))return r.fulfill({response:await r.fetch({url:url.replace(nextIndex.release,oldIndex.release)})});
    return r.fulfill({status:404});
   });
   await page.addInitScript(()=>{window.releaseEvents=[];window.addEventListener('atlas-release-change',e=>window.releaseEvents.push(e.detail))});
   await page.goto(base+'yolculuk.html');await page.locator('#trip-load').click();
   await page.locator('#trip-controls').waitFor();
   assert.equal(newRequests,1);
   assert.deepEqual(await page.evaluate(()=>window.releaseEvents),[nextIndex.release]);
   assert.match(await page.locator('#trip-status').textContent(),new RegExp(nextIndex.release.slice(0,12)));
   // Explicit refresh checks the manifest even after a successful load.
   await page.locator('#trip-load').click();await page.waitForFunction(()=>!document.querySelector('#trip-controls').hidden&&!document.querySelector('#trip-load').disabled);
   assert.equal(newRequests,2);
   await ctx.close();
   // Duplicate ID in distinct province packages, with a self-consistent manifest digest.
   const bad=await browser.newPage();
   await bad.route('**/preview-data/index.json',async r=>{
    const response=await r.fetch(),doc=await response.json();
    const a=doc.provinces[0].categories.find(c=>c.type==='gezi'),b=doc.provinces[1].categories.find(c=>c.type==='gezi');
    b.ids=[a.ids[0]];await r.fulfill({json:rehash(doc)});
   });
   await bad.goto(base+'kesfet.html');
   await bad.waitForFunction(()=>document.querySelector('#explore-state').textContent.includes('global_duplicate'));
   assert.equal(await bad.locator('.explore-card').count(),0);
   await bad.goto(base+'yolculuk.html');await bad.locator('#trip-load').click();
   await bad.waitForFunction(()=>document.querySelector('#trip-status').textContent.includes('global_duplicate'));
   assert.equal(await bad.locator('#trip-controls').isVisible(),false);
   await bad.close();
   console.log('IDENTITY',engine.name(),'PASS');
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
