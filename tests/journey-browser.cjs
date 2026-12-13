const {chromium,webkit}=require('playwright');
const assert=require('node:assert/strict');
const base='http://127.0.0.1:8000/turkiye-atlasi/';
async function pick(page,selector,name){
 const val=await page.locator(selector+' option').evaluateAll((opts,n)=>opts.find(o=>o.textContent.startsWith(n+' · '))?.value,name);
 assert.ok(val,name);await page.locator(selector).selectOption(val);
}
(async()=>{
 for(const engine of [chromium,webkit]){
  const browser=await engine.launch();
  try{
   const page=await browser.newPage({viewport:{width:390,height:800}});
   const errors=[],requests=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(r.url().includes('/preview-data/'))requests.push(r.url())});
   await page.goto(base+'kesfet.html?il=54&tur=sarj');
   await page.waitForFunction(()=>document.querySelectorAll('.favorite-toggle').length===2);
   for(const b of await page.locator('.favorite-toggle').all())await b.click();
   await page.waitForFunction(()=>document.querySelectorAll('.favorite-toggle[aria-pressed=true]').length===2);
   await page.goto(base+'yolculuk.html');const before=requests.length;
   assert.equal(await page.locator('#trip-controls').isVisible(),false);
   await page.locator('#trip-load').click();await page.locator('#trip-controls').waitFor();
   assert.equal(requests.length-before,5,'pinned index and five packages');
   await pick(page,'#trip-start','Sentetik Müze');await pick(page,'#trip-end','Sentetik Kale');
   assert.match(await page.locator('#trip-distance').textContent(),/kuş uçuşu/);
   assert.equal(await page.locator('#trip-stops li').count(),2);
   assert.ok(await page.locator('#trip-nearby article').count()>=2);
   await page.locator('#trip-only-favorites').check();
   assert.equal(await page.locator('#trip-stop option').count(),3);
   await pick(page,'#trip-stop','Sentetik Şarj A');await page.locator('#trip-add').click();
   await pick(page,'#trip-stop','Sentetik Şarj B');await page.locator('#trip-add').click();
   assert.equal(await page.locator('#trip-stops li').count(),4);
   assert.match(await page.locator('#trip-stops li').nth(2).textContent(),/0.0 km/);
   await page.getByRole('button',{name:'Durağı yukarı taşı'}).last().click();
   assert.match(await page.locator('#trip-stops li').nth(1).textContent(),/Şarj B/);
   await page.getByRole('button',{name:'Durağı çıkar'}).first().click();
   assert.equal(await page.locator('#trip-stops li').count(),3);
   await page.locator('#trip-type').selectOption('akaryakit');
   assert.ok((await page.locator('#trip-nearby article h3').allTextContents()).every(n=>n==='Sentetik Yakıt'));
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   await page.goto(base+'kesfet-demo.html');
   await page.locator('#trip-load').click();await page.locator('#trip-controls').waitFor();
   await pick(page,'#trip-start','Sentetik Müze');await pick(page,'#trip-end','Sentetik Kale');
   assert.equal(await page.locator('#trip-stops li').count(),2);
   assert.deepEqual(errors,[]);
   await page.route('**/iller/54/sarj.json',r=>r.fulfill({contentType:'application/json',body:'{}'}));
   await page.goto(base+'yolculuk.html');await page.locator('#trip-load').click();
   await page.waitForFunction(()=>document.querySelector('#trip-status').textContent.includes('Veri doğrulanamadı'));
   assert.equal(await page.locator('#trip-controls').isVisible(),false);
   console.log('JOURNEY',engine.name(),'PASS');
   await page.close();
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
