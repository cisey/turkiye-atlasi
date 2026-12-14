const {chromium,webkit}=require('playwright');
const assert=require('node:assert/strict');
const base='http://127.0.0.1:8000/turkiye-atlasi/';
(async()=>{
 for(const engine of [chromium,webkit]){
  const browser=await engine.launch();
  try{
   const page=await browser.newPage({viewport:{width:390,height:800}});
   const requests=[],errors=[];
   page.on('pageerror',e=>errors.push(e.message));
   page.on('request',r=>{if(r.url().includes('/scale-preview-data/'))requests.push(r.url())});
   await page.goto(base+'kesfet.html');
   await page.locator('.explore-card').waitFor();
   await page.evaluate(()=>localStorage.setItem('turkiye-atlasi:synthetic-favorites:v1','{"format":"atlas-synthetic-favorites-v1","items":[]}'));
   await page.getByRole('link',{name:'Parçalı veri önizlemesini aç'}).click();
   await page.waitForFunction(()=>document.querySelectorAll('.explore-card').length===50);
   assert.equal(requests.length,3,'root + province + page');
   assert.equal(await page.locator('.favorite-toggle').count(),0);
   assert.equal(await page.locator('#map-count').textContent(),'50 kayıt · 1 konum');
   await page.locator('.map-card-button').first().click();
   assert.equal(await page.locator('.explore-card[data-selected=true]').count(),1);
   for(let i=0;i<4;i++)await page.locator('#scale-next').click();
   assert.equal(requests.length,3,'card pagination needs no new fetch');
   await page.locator('#scale-next').click();
   await page.waitForFunction(()=>document.querySelector('#explore-summary').textContent.includes('veri sayfası 2/'));
   assert.equal(requests.length,4);
   await page.locator('#explore-query').fill('not found');
   assert.equal(await page.locator('.explore-card').count(),0);
   assert.equal(await page.locator('.map-pin').count(),0);
   assert.equal(await page.locator('#scale-next').isDisabled(),true);
   await page.locator('#explore-query').fill('');
   await page.locator('#scale-prev').click();
   await page.waitForFunction(()=>document.querySelector('#explore-summary').textContent.includes('veri sayfası 1/'));
   await page.locator('[data-kind=lezzet]').click();
   await page.waitForFunction(()=>document.querySelector('#explore-state').textContent.includes('örnek veri yok'));
   assert.equal(await page.locator('.explore-card').count(),0);
   assert.equal(await page.evaluate(()=>localStorage.getItem('turkiye-atlasi:synthetic-favorites:v1')),'{"format":"atlas-synthetic-favorites-v1","items":[]}');
   await page.getByRole('link',{name:'Küçük örnek veri ekranına dön'}).click();
   await page.locator('.favorite-toggle').waitFor();
   assert.deepEqual(errors,[]);
   await page.close();
   console.log(engine.name()+' SHARED V3 DISCOVERY PASS');
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
