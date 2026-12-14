const {chromium,webkit}=require('playwright');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const canonical=x=>Array.isArray(x)?'['+x.map(canonical).join(',')+']':x!==null&&typeof x==='object'?'{'+Object.keys(x).sort().map(k=>JSON.stringify(k)+':'+canonical(x[k])).join(',')+'}':JSON.stringify(x);
const sha=raw=>createHash('sha256').update(raw).digest('hex');
const base='http://127.0.0.1:8000/turkiye-atlasi/';
const key='turkiye-atlasi:synthetic-favorites:v1',v2key='turkiye-atlasi:synthetic-favorites:v2',backup=v2key+':corrupt-backup';
(async()=>{
 for(const engine of [chromium,webkit]){
  const browser=await engine.launch();
  try{
   const ctx=await browser.newContext(),page=await ctx.newPage(),other=await ctx.newPage();
   await page.goto(base+'kesfet-demo.html?il=54&tur=sarj');
   await page.waitForFunction(()=>document.querySelectorAll('.favorite-toggle').length===2);
   await page.locator('.favorite-toggle').first().click();
   await page.locator('.favorite-toggle[aria-pressed=true]').waitFor();
   const original=await page.evaluate(k=>localStorage.getItem(k),key);
   await other.goto(base+'kesfet-demo.html');
   // Populate v1 session cache before opening v2 in the same tab.
   await page.goto(base+'kesfet.html?il=54&tur=sarj');
   await page.waitForFunction(()=>document.querySelectorAll('.explore-card').length===2);
   assert.ok(await page.evaluate(()=>[...document.querySelectorAll('.explore-card')].every(x=>x.dataset.recordId.startsWith('synthetic:sarj:'))));
   const v1Cache=await page.evaluate(()=>sessionStorage.getItem('turkiye-atlasi:synthetic-index:v3:'+new URL('./preview-data/',location.href).href));
   assert.equal(JSON.parse(v1Cache).format,'atlas-synthetic-preview-v1');
   // Use actual HTTP v2 packages in a separate preview path.
   await page.goto(base+'identity-v2/kesfet.html?il=54&tur=sarj');
   await page.locator('#favorites-migrate').waitFor();
   await page.waitForFunction(()=>document.querySelectorAll('.explore-card').length===2);
   assert.ok(await page.evaluate(()=>[...document.querySelectorAll('.explore-card')].every(x=>x.dataset.recordId.startsWith('synthetic:place:'))));
   const v2Cache=await page.evaluate(()=>sessionStorage.getItem('turkiye-atlasi:synthetic-index:v3:'+new URL('./preview-data/',location.href).href));
   assert.equal(JSON.parse(v2Cache).format,'atlas-synthetic-preview-v2');
   await page.goto(base+'kesfet.html?il=54&tur=sarj');
   await page.waitForFunction(()=>document.querySelectorAll('.explore-card').length===2);
   assert.ok(await page.evaluate(()=>[...document.querySelectorAll('.explore-card')].every(x=>x.dataset.recordId.startsWith('synthetic:sarj:'))));
   assert.equal(await page.evaluate(()=>sessionStorage.getItem('turkiye-atlasi:synthetic-index:v3:'+new URL('./preview-data/',location.href).href)),v1Cache);
   await page.goto(base+'identity-v2/kesfet.html?il=54&tur=sarj');
   await page.locator('#favorites-migrate').waitFor();
   await page.waitForFunction(()=>document.querySelectorAll('.explore-card').length===2);
   assert.equal(await page.evaluate(()=>sessionStorage.getItem('turkiye-atlasi:synthetic-index:v3:'+new URL('./preview-data/',location.href).href)),v2Cache);
   // A tampered migration document is rejected without any local write.
   const glob='**/identity-migration.json';
   await page.route(glob,r=>r.fulfill({status:200,body:'{}',contentType:'application/json'}));
   await page.locator('#favorites-migrate').click();
   await page.waitForFunction(()=>document.querySelector('#favorite-feedback').textContent.includes('migration_digest'));
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),key),original);
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),backup),null);
   await page.unroute(glob);
   // Another cooperating page changes the list during verification.
   let releaseGate,startedGate;
   const gate=new Promise(resolve=>{releaseGate=resolve}),started=new Promise(resolve=>{startedGate=resolve});
   await page.route(glob,async r=>{startedGate();await gate;await r.continue()});
   await page.locator('#favorites-migrate').click();
   await started;
   const changed=await other.evaluate(async k=>{
    const item=AtlasFavorites.read().items[0];
    await AtlasFavorites.remove(item.id);
    return localStorage.getItem(k);
   },key);
   page.once('dialog',d=>d.accept());releaseGate();
   await page.waitForFunction(()=>document.querySelector('#favorite-feedback').textContent.includes('Favori listesi değişti'));
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),key),changed);
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),backup),null);
   await page.unroute(glob);
   await other.evaluate(({key,original})=>localStorage.setItem(key,original),{key,original});
   await page.reload();await page.locator('#favorites-migrate').waitFor();
   // Without Web Locks do not attempt the destructive migration.
   await page.evaluate(()=>Object.defineProperty(navigator,'locks',{value:undefined,configurable:true}));
   page.once('dialog',d=>d.accept());await page.locator('#favorites-migrate').click();
   await page.waitForFunction(()=>document.querySelector('#favorite-feedback').textContent.includes('sekme kilidini desteklemiyor'));
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),key),original);
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),backup),null);
   await page.reload();await page.locator('#favorites-migrate').waitFor();
   // Inject a backup write failure; active data must remain untouched.
   await page.evaluate(k=>{const write=Storage.prototype.setItem;Storage.prototype.setItem=function(name,value){if(name.startsWith(k))throw Error('quota');return write.call(this,name,value)}},backup);
   page.once('dialog',d=>d.accept());await page.locator('#favorites-migrate').click();
   await page.waitForFunction(()=>document.querySelector('#favorite-feedback').textContent.includes('kaydedilemedi'));
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),key),original);
   await page.reload();await page.locator('#favorites-migrate').waitFor();
   page.once('dialog',d=>d.accept());await page.locator('#favorites-migrate').click();
   await page.locator('.favorite-toggle[aria-pressed=true]').waitFor();
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),backup),original);
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),key),original);
   const v2raw=await page.evaluate(k=>localStorage.getItem(k),v2key);
   assert.equal(JSON.parse(v2raw).format,'atlas-synthetic-favorites-v2');
   await other.evaluate(async()=>{await AtlasFavorites.remove(AtlasFavorites.read().items[0].id)});
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),v2key),v2raw);
   await page.goto(base+'identity-v2/favoriler.html');
   await page.locator('.favorite-card').getByRole('link',{name:'Keşifte aç'}).click();
   await page.locator('.explore-card[data-selected=true]').waitFor();
   // A real new package changes a different record, not the saved identity.
   const saved=JSON.parse(v2raw).items[0],old=JSON.parse(v2Cache);
   const category=old.provinces.find(p=>p.code===saved.province_code).categories.find(c=>c.type===saved.type);
   const oldUrl=base+'identity-v2/preview-data/releases/'+old.release+'/'+category.path;
   const originalPackage=await page.evaluate(async url=>(await fetch(url)).json(),oldUrl);
   const changedPackage=JSON.parse(JSON.stringify(originalPackage));
   const unrelated=changedPackage.records.find(r=>r.id!==saved.id);
   assert.ok(unrelated);unrelated.name='Sentetik Başka kayıt güncellendi';
   let nextIndex,body;
   function updatePackage(doc){
    body=JSON.stringify(doc)+'\n';
    nextIndex=JSON.parse(JSON.stringify(old));delete nextIndex.release;
    nextIndex.provinces.find(p=>p.code===saved.province_code).categories.find(c=>c.type===saved.type).sha256=sha(body);
    nextIndex.release=sha(canonical(nextIndex)+'\n');
   }
   updatePackage(changedPackage);
   assert.notEqual(nextIndex.release,old.release);
   await page.route('**/identity-v2/preview-data/index.json',r=>r.fulfill({json:nextIndex}));
   await page.route('**/identity-v2/preview-data/releases/**',async r=>{
    const url=r.request().url();
    if(!url.includes('/'+nextIndex.release+'/'))return r.fulfill({status:404,body:'old release removed'});
    if(url.endsWith('/'+category.path))return r.fulfill({body,contentType:'application/json'});
    return r.fulfill({response:await r.fetch({url:url.replace(nextIndex.release,old.release)})});
   });
   const reopen=async()=>{
    await page.evaluate(()=>sessionStorage.removeItem('turkiye-atlasi:synthetic-index:v3:'+new URL('./preview-data/',location.href).href));
    await page.goto(base+'identity-v2/favoriler.html');
    await page.locator('.favorite-card').getByRole('link',{name:'Keşifte aç'}).click();
    await page.waitForFunction(()=>document.querySelectorAll('.explore-card').length===2);
   };
   await reopen();
   const selected=page.locator('.explore-card[data-selected=true]');
   await selected.waitFor();
   assert.equal(await selected.getAttribute('data-record-id'),saved.id);
   assert.equal(await page.locator('.favorite-toggle[aria-pressed=true]').count(),1);
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),v2key),v2raw);
   assert.equal(await page.evaluate(()=>JSON.parse(sessionStorage.getItem('turkiye-atlasi:synthetic-index:v3:'+new URL('./preview-data/',location.href).href)).release),nextIndex.release);
   // Changed metadata for the same ID requires review, not automatic acceptance.
   const changedSaved=changedPackage.records.find(r=>r.id===saved.id);
   changedSaved.name='Sentetik İncelenmesi gereken yeni ad';updatePackage(changedPackage);
   await reopen();
   await page.waitForFunction(()=>document.querySelector('#favorite-feedback').textContent.includes('doğrulanamadı'));
   assert.equal(await page.locator('.explore-card[data-selected=true]').count(),0);
   assert.equal(await page.locator('.favorite-toggle[aria-pressed=true]').count(),0);
   await page.locator('.favorite-toggle[data-record-id="'+saved.id+'"]').click();
   await page.waitForFunction(()=>document.querySelector('#favorite-feedback').textContent.includes('kimlik bilgisi değişmiş'));
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),v2key),v2raw);
   console.log('V2 FAVORITE RELEASE CONTINUITY',engine.name(),'PASS');
   await ctx.close();
   console.log('IDENTITY HTTP MIGRATION',engine.name(),'PASS');
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
