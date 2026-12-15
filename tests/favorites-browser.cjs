const {chromium,webkit}=require('playwright');
const assert=require('node:assert/strict');
const base='http://127.0.0.1:8000/turkiye-atlasi/';
const key='turkiye-atlasi:synthetic-favorites:v1';
(async()=>{
 for(const engine of [chromium,webkit]){
  const browser=await engine.launch();
  try{
   const page=await browser.newPage({viewport:{width:390,height:800}});
   const errors=[];page.on('pageerror',e=>errors.push(e.message));
   await page.goto(base+'kesfet.html');
   await page.locator('.favorite-toggle').waitFor();
   await page.locator('.favorite-toggle').click();
   await page.locator('.favorite-toggle[aria-pressed=true]').waitFor();
   await page.reload();await page.locator('.favorite-toggle[aria-pressed=true]').waitFor();
   await page.locator('[data-kind=akaryakit]').click();
   await page.waitForFunction(()=>document.querySelector('.explore-card h2')?.textContent==='Sentetik Yakıt');
   await page.locator('.favorite-toggle').click();await page.locator('.favorite-toggle[aria-pressed=true]').waitFor();
   await page.locator('#explore-province').selectOption('54');
   await page.locator('[data-kind=lezzet]').click();
   await page.waitForFunction(()=>document.querySelector('.explore-card h2')?.textContent==='Sentetik Lokanta');
   await page.locator('.favorite-toggle').click();await page.locator('.favorite-toggle[aria-pressed=true]').waitFor();
   await page.locator('[data-kind=sarj]').click();
   await page.waitForFunction(()=>document.querySelectorAll('.favorite-toggle').length===2);
   for(const b of await page.locator('.favorite-toggle').all())await b.click();
   await page.waitForFunction(()=>document.querySelectorAll('.favorite-toggle[aria-pressed=true]').length===2);
   await page.locator('#favorites-link').click();
   await page.locator('.favorite-card').first().waitFor();
   assert.equal(await page.locator('.favorite-card').count(),5);
   const saved=await page.evaluate(k=>JSON.parse(localStorage.getItem(k)),key);
   assert.equal(new Set(saved.items.map(x=>x.id)).size,5);
   assert.equal(saved.items.filter(x=>x.type==='sarj').length,2);
   assert.ok(saved.items.every(x=>!Object.hasOwn(x,'lat')&&!Object.hasOwn(x,'lon')));
   const last=page.locator('.favorite-card').last();const id=await last.getAttribute('data-favorite-id');
   await last.locator('.favorite-open').click();
   await page.locator('.explore-card[data-selected=true]').waitFor();
   assert.equal(await page.locator('.explore-card[data-selected=true]').getAttribute('data-record-id'),id);
   await page.locator('.explore-card[data-selected=true] .favorite-toggle').click();
   await page.locator('.explore-card[data-selected=true] .favorite-toggle[aria-pressed=false]').waitFor();
   await page.locator('#favorites-link').click();assert.equal(await page.locator('.favorite-card').count(),4);
   await page.locator('.favorite-remove').first().click();await page.waitForFunction(()=>document.querySelectorAll('.favorite-card').length===3);
   // Corrupt list must not be silently discarded or overwritten.
   await page.evaluate(k=>localStorage.setItem(k,'{bad'),key);
   await page.reload();assert.equal(await page.locator('#favorites-reset').isVisible(),true);
   await page.goto(base+'kesfet.html');await page.locator('.favorite-toggle').waitFor();await page.locator('.favorite-toggle').click();
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),key),'{bad');
   await page.goto(base+'favoriler.html');page.once('dialog',d=>d.accept());await page.locator('#favorites-reset').click();
   await page.waitForFunction(()=>document.querySelector('#favorites-count').textContent==='0 kayıt');
   assert.equal(await page.evaluate(k=>localStorage.getItem(k+':corrupt-backup'),key),'{bad');
   // Portable HTML has an in-page favorites panel, no external favorite page required.
   await page.goto(base+'kesfet-demo.html?il=54&tur=sarj');
   await page.waitForFunction(()=>document.querySelectorAll('.favorite-toggle').length===2);
   await page.locator('.favorite-toggle').first().click();
   await page.locator('.favorite-card').waitFor();
   await page.locator('.favorite-card').getByRole('link',{name:'Keşifte aç',exact:true}).click();
   await page.locator('.explore-card[data-selected=true]').waitFor();
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   assert.deepEqual(errors,[]);
   await page.close();
   const denied=await browser.newPage();
   await denied.addInitScript(()=>{Storage.prototype.setItem=function(){throw new Error('quota')}});
   await denied.goto(base+'kesfet.html');await denied.locator('.favorite-toggle').waitFor();await denied.locator('.favorite-toggle').click();
   assert.equal(await denied.locator('.favorite-toggle').getAttribute('aria-pressed'),'false');
   await denied.waitForFunction(()=>document.querySelector('#favorite-feedback').textContent.includes('kaydedilemedi'));
   await denied.close();
   console.log('FAVORITES',engine.name(),'PASS');
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
