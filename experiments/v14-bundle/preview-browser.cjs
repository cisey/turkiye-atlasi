const assert=require('node:assert/strict');
const fs=require('node:fs');
const {chromium,webkit}=require('playwright');
const pins=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const base='http://127.0.0.1:8000/turkiye-atlasi/bundle-http-preview/';
const KEY='turkiye-atlasi:synthetic-bundle-favorites:v1';
const legacy=['turkiye-atlasi:synthetic-favorites:v1','turkiye-atlasi:synthetic-favorites:v2','turkiye-atlasi:synthetic-lifecycle-review:v1'];
const url=release=>base+release+'/bundle-demo.html';
(async()=>{
 for(const engine of [chromium,webkit]){
  const browser=await engine.launch();
  try{
   const context=await browser.newContext({viewport:{width:390,height:800}}),page=await context.newPage(),errors=[];
   page.on('pageerror',e=>errors.push(e.message));
   const state=s=>page.locator('#status[data-status="'+s+'"]').waitFor();
   const review=s=>page.locator('#review[data-status="'+s+'"]:visible').waitFor();
   const raw=()=>page.evaluate(key=>localStorage.getItem(key),KEY);
   const saved=async()=>JSON.parse(await raw()).items;
   const find=(area,id)=>page.locator(area+' article[data-id="'+id+'"]');
   const inspect=id=>find('#favorites',id).getByRole('button',{name:'Favoriyi incele'}).click();
   async function open(release){await page.goto(url(release));await state('ready')}
   async function search(){await page.locator('#query').fill('İZMİT');await page.locator('#search').click();await state('complete')}
   await open(pins.a);
   await page.evaluate(keys=>keys.forEach((key,i)=>localStorage.setItem(key,'sentinel-'+i)),legacy);
   await search();assert.equal(await page.locator('#results article').count(),8);
   for(const id of [pins.ids[0],pins.ids[1],pins.ids[3],pins.ids[4]]){
    await find('#results',id).getByRole('button',{name:'Kaydı doğrula'}).click();
    await page.locator('#detail[data-status=verified]').waitFor();
    await page.locator('#save-favorite').click();await state('saved');
   }
   const before=await raw();assert.equal((await saved()).length,4);
   const oldSnapshot=(await saved())[2];
   await open(pins.b);assert.equal(await raw(),before);await search();
   assert.equal(await page.locator('#results article').count(),6);
   assert.equal(await find('#results',pins.ids[0]).count(),0);
   await inspect(pins.ids[4]);await review('active');assert.equal(await raw(),before);
   await inspect(pins.ids[1]);await review('tombstone');assert.equal(await raw(),before);
   assert.equal(await page.locator('#confirm-review').count(),0);
   await inspect(pins.ids[3]);await review('metadata_review');
   assert.match(await page.locator('#review').textContent(),/40\.03, 30/);
   assert.match(await page.locator('#review').textContent(),/40\.5, 30\.5/);
   await page.locator('#cancel-review').click();assert.equal(await raw(),before);
   await inspect(pins.ids[3]);await review('metadata_review');
   await page.locator('#confirm-review').click();await state('saved');
   const moved=(await saved()).find(x=>x.id===pins.ids[3]);assert.equal(moved.lat,40.5);assert.equal(moved.lon,30.5);
   assert.notEqual(moved.release,oldSnapshot.release);
   await inspect(pins.ids[0]);await review('redirect_review');
   const preRedirect=await raw();await page.locator('#cancel-review').click();assert.equal(await raw(),preRedirect);
   await inspect(pins.ids[0]);await review('redirect_review');
   await page.locator('#confirm-review').click();await state('saved');
   assert.ok((await saved()).some(x=>x.id===pins.ids[2]));
   assert.ok(!(await saved()).some(x=>x.id===pins.ids[0]));
   // Reload older version: a newer snapshot is never silently rolled back.
   const after=await raw();await open(pins.a);await inspect(pins.ids[3]);await review('metadata_review');assert.equal(await raw(),after);
   // A mixed release must not open even if the alternate root is valid.
   await page.route('**/'+pins.b+'/lifecycle-preview-data/index.json',async route=>{
    const response=await context.request.get(base+pins.a+'/lifecycle-preview-data/index.json');
    await route.fulfill({status:200,body:await response.body(),contentType:'application/json'});
   });
   await page.goto(url(pins.b));await state('error');assert.ok(await page.locator('#search').isDisabled());assert.equal(await raw(),after);
   await page.unroute('**/'+pins.b+'/lifecycle-preview-data/index.json');
   await open(pins.b);
   // Data-backed review rejects missing parts without mutating any snapshot.
   await page.route('**/lifecycle-preview-data/releases/**',r=>r.fulfill({status:404,body:'missing'}));
   await inspect(pins.ids[1]);await state('error');assert.equal(await raw(),after);
   await page.unroute('**/lifecycle-preview-data/releases/**');
   // Shared storage CAS protects a proposal from other-tab changes.
   await open(pins.a);await inspect(pins.ids[3]);await review('metadata_review');
   const second=await context.newPage();await second.goto(url(pins.a));
   const changed=await second.evaluate(key=>{const doc=JSON.parse(localStorage.getItem(key));doc.items.reverse();const raw=JSON.stringify(doc);localStorage.setItem(key,raw);return raw},KEY);
   await state('conflict');assert.equal(await page.locator('#confirm-review').count(),0);assert.equal(await raw(),changed);
   await second.close();
   // Storage sentinels and private build input stay outside preview.
   assert.deepEqual(await page.evaluate(keys=>keys.map(k=>localStorage.getItem(k)),legacy),legacy.map((_,i)=>'sentinel-'+i));
   for(const release of [pins.a,pins.b]){
    for(const path of ['ledger.json','manifest.json','index.json'])assert.equal((await context.request.get(base+release+'/'+path)).status(),404);
   }
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   assert.deepEqual(errors,[]);
   console.log('BUNDLE INTEGRATED HTTP PASS '+engine.name()+' search -> favorites -> new release, metadata/coordinates, redirects, tombstone, mixed root, storage CAS, no ledger');
   await context.close();
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
