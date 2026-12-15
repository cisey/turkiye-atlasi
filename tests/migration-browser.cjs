const {chromium,webkit}=require('playwright');
const assert=require('node:assert/strict');
const base='http://127.0.0.1:8000/turkiye-atlasi/';
const key='turkiye-atlasi:synthetic-favorites:v1';
const v2key='turkiye-atlasi:synthetic-favorites:v2',backup=v2key+':corrupt-backup';
(async()=>{
 for(const engine of [chromium,webkit]){
  const browser=await engine.launch();
  try{
   const page=await browser.newPage({viewport:{width:390,height:800}}),errors=[];
   page.on('pageerror',e=>errors.push(e.message));
   await page.goto(base+'kesfet-demo.html?il=54&tur=sarj');
   await page.waitForFunction(()=>document.querySelectorAll('.favorite-toggle').length===2);
   for(const b of await page.locator('.favorite-toggle').all())await b.click();
   await page.waitForFunction(()=>document.querySelectorAll('.favorite-toggle[aria-pressed=true]').length===2);
   const original=await page.evaluate(k=>localStorage.getItem(k),key);
   await page.goto(base+'kimlik-demo.html?il=54&tur=sarj');
   await page.locator('#favorites-migrate').waitFor();
   await page.waitForFunction(()=>document.querySelectorAll('.explore-card').length===2);
   assert.equal(await page.locator('.favorite-toggle[aria-pressed=true]').count(),0);
   // Cancellation leaves exact bytes and no backup.
   page.once('dialog',d=>d.dismiss());await page.locator('#favorites-migrate').click();
   await page.waitForFunction(()=>!document.querySelector('#favorites-migrate').disabled);
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),key),original);
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),backup),null);
   // One wrong snapshot refuses the entire migration.
   const wrong=JSON.parse(original);wrong.items[0].name='Sentetik Yanlış';
   await page.evaluate(({key,wrong})=>localStorage.setItem(key,JSON.stringify(wrong)),{key,wrong});
   await page.reload();await page.locator('#favorites-migrate').waitFor();
   await page.locator('#favorites-migrate').click();
   await page.waitForFunction(()=>document.querySelector('#favorite-feedback').textContent.includes('migration_unresolved'));
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),key),JSON.stringify(wrong));
   // Full backup slots must prevent replacement.
   await page.evaluate(({key,backup,original})=>{localStorage.setItem(key,original);for(const suffix of ['',' :2',' :3'])localStorage.setItem(backup+suffix.replace(' ',''),'old'+suffix)},{key,backup,original});
   await page.reload();await page.locator('#favorites-migrate').waitFor();
   page.once('dialog',d=>d.accept());await page.locator('#favorites-migrate').click();
   await page.waitForFunction(()=>document.querySelector('#favorite-feedback').textContent.includes('yuvası dolu'));
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),key),original);
   await page.evaluate(k=>localStorage.removeItem(k+':3'),backup);
   page.once('dialog',d=>d.accept());await page.locator('#favorites-migrate').click();
   await page.waitForFunction(()=>document.querySelectorAll('.favorite-toggle[aria-pressed=true]').length===2);
   assert.equal(await page.evaluate(k=>localStorage.getItem(k+':3'),backup),original);
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),key),original);
   const migrated=await page.evaluate(k=>JSON.parse(localStorage.getItem(k)),v2key);
   assert.equal(migrated.format,'atlas-synthetic-favorites-v2');
   assert.equal(migrated.items.length,2);
   assert.equal(new Set(migrated.items.map(x=>x.id)).size,2);
   assert.ok(migrated.items.every(x=>/^synthetic:place:[a-f0-9]{32}$/.test(x.id)));
   await page.reload();await page.waitForFunction(()=>document.querySelectorAll('.favorite-toggle[aria-pressed=true]').length===2);
   assert.equal(await page.locator('#favorites-migrate').isVisible(),false);
   await page.locator('.favorite-card').first().getByRole('link',{name:'Keşifte aç'}).click();
   await page.locator('.explore-card[data-selected=true]').waitFor();
   await page.locator('#trip-load').click();await page.locator('#trip-controls').waitFor();
   const v2raw=await page.evaluate(k=>localStorage.getItem(k),v2key);
   await page.goto(base+'kesfet-demo.html?il=54&tur=sarj');
   await page.waitForFunction(()=>document.querySelectorAll('.favorite-toggle[aria-pressed=true]').length===2);
   await page.locator('.favorite-toggle').first().click();
   await page.waitForFunction(()=>document.querySelectorAll('.favorite-toggle[aria-pressed=true]').length===1);
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),v2key),v2raw);
   await page.goto(base+'kimlik-demo.html?il=54&tur=sarj');
   await page.waitForFunction(()=>document.querySelectorAll('.favorite-toggle[aria-pressed=true]').length===2);
   assert.equal(await page.locator('#favorites-migrate').isVisible(),false);
   assert.deepEqual(errors,[]);
   console.log('IDENTITY MIGRATION',engine.name(),'PASS');
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
