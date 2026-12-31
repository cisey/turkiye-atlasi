const {chromium,webkit}=require(process.env.ATLAS_PLAYWRIGHT_PATH||'playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const crypto=require('node:crypto');
const origin='https://cisey.github.io/turkiye-atlasi/';
const html=fs.readFileSync('yerel-atlas.html','utf8');
const revision='a'.repeat(40),sourceRevision='b'.repeat(40);
const fixture=(id,name,type,district,location_status,lat=null,lon=null,more={})=>({source_id:id,name,type,province:'Kocaeli',district,location_status,lat,lon,review_status:'approved',reuse_approved:true,source_url:'https://www.openstreetmap.org/node/1',source_license:'ODbL-1.0',...more});
const rows41=[
 fixture('fixture:1','Örnek Otel','otel','İzmit','verified_access',40.769,29.942,{
 address:'Örnek Mahallesi 1',official_stars:{provider:'kultur-turizm-bakanligi',reuse_approved:true,value:3,record_id:'fixture-bakanlik-1',matched_name:'ÖRNEK OTEL',matched_province:'Kocaeli',matched_district:'İzmit',matched_address:'Örnek Mahallesi 1',source_url:'https://tga.gov.tr/kultur-ve-turizm-bakanligi-belgeli-konaklama-tesisleri',identity_evidence_url:'https://example.com/fixture-identification',verified_on:'2026-12-31',match_key:JSON.stringify(['ornek otel','kocaeli','izmit','ornek mahallesi 1'])}
 }),
 fixture('fixture:2','Örnek Pansiyon','pansiyon','Kartepe','verified_pin',40.77,29.95),
 fixture('fixture:3','Örnek Öğretmenevi','ogretmenevi','İzmit','unknown'),
];
const doc41={format:'konaklama-atlas-approved-province-v1',publication_approved:true,source_revision:sourceRevision,province:'Kocaeli',province_code:'41',records:rows41};
const doc54={...doc41,province:'Sakarya',province_code:'54',records:[{...fixture('fixture:4','Örnek Apart','apart','Geyve','unknown'),province:'Sakarya'}]};
const docs={'41':JSON.stringify(doc41),'54':JSON.stringify(doc54)};
const sha=value=>crypto.createHash('sha256').update(value).digest('hex');
const config={format:'konaklama-atlas-release-v1',publication_approved:true,revision,source_revision:sourceRevision,parts:{Kocaeli:{code:'41',sha256:sha(docs['41'])},Sakarya:{code:'54',sha256:sha(docs['54'])}}};
assert.equal(html.split('const KONAKLAMA_RELEASE=null;').length,2,'production gate must remain closed until an explicitly reviewed release');
async function countCards(page,n){await page.waitForFunction(n=>[...document.querySelectorAll('.record-card')].length===n&&!request,n)}
(async()=>{
 for(const engine of process.env.ATLAS_BROWSER_ONLY==='chromium'?[chromium]:[chromium,webkit]){
  const browser=await engine.launch(engine===chromium&&process.env.ATLAS_CHROMIUM_EXE?{executablePath:process.env.ATLAS_CHROMIUM_EXE}:{});
  try{
   for(const width of [360,390,1280]){
    const context=await browser.newContext({viewport:{width,height:820},serviceWorkers:'block'}),page=await context.newPage();
    let enabled=false,tamper=false;
    const errors=[],lodgingRequests=[];
    page.on('pageerror',e=>errors.push(e.message));
    await context.route('**/*',async route=>{
     const u=new URL(route.request().url());
     if(u.origin==='https://cisey.github.io'&&u.pathname.startsWith('/turkiye-atlasi/')){
      const file=u.pathname.slice('/turkiye-atlasi/'.length)||'index.html';
      if(file==='yerel-atlas.html')return route.fulfill({body:enabled?html.replace('const KONAKLAMA_RELEASE=null;', 'const KONAKLAMA_RELEASE='+JSON.stringify(config)+';'):html,contentType:'text/html; charset=utf-8'});
      if(['index.html','manifest.webmanifest','atlas-icon.svg','vendor/leaflet.css','vendor/leaflet.js'].includes(file))return route.fulfill({path:file,contentType:file.endsWith('.html')?'text/html; charset=utf-8':file.endsWith('.css')?'text/css':file.endsWith('.js')?'application/javascript':file.endsWith('.svg')?'image/svg+xml':'application/manifest+json'});
     }
     if(u.hostname==='raw.githubusercontent.com'&&u.pathname.includes('/konaklama/')){
      lodgingRequests.push(u.pathname);const m=u.pathname.match(/konaklama-(\d\d)\.json$/);
      if(!m||!docs[m[1]]||!u.pathname.includes('/'+revision+'/'))return route.fulfill({status:404,headers:{'access-control-allow-origin':'*'}});
      return route.fulfill({body:docs[m[1]]+(tamper?' ':''),contentType:'application/json',headers:{'access-control-allow-origin':'*'}});
     }
     if(u.hostname==='raw.githubusercontent.com'&&u.pathname.includes('/yemek/')&&u.pathname.includes('/data/iller/')){
      const il=decodeURIComponent(u.pathname.split('/').at(-1).replace('.json',''));return route.fulfill({json:{schema_version:2,il,I:[{id:'food-test',n:'Örnek lokanta',c:'İzmit',t:'Lokanta',S:'Türk & Aile Restoranı',p:4.8,y:100,e:40.769,b:29.942,l:'https://www.google.com/maps?cid=12345'}]},headers:{'access-control-allow-origin':'*'}});
     }
     if(u.hostname==='raw.githubusercontent.com'&&(u.pathname.includes('/gezi/')||u.pathname.includes('/akaryakit-sarj/')))return route.fulfill({json:[],headers:{'access-control-allow-origin':'*'}});
     return route.abort();
    });
    await page.goto(origin);await page.waitForURL('**/yerel-atlas.html');await countCards(page,1);
    assert.equal(await page.locator('#explore-kind-tabs [data-kind=konaklama]').isVisible(),false);
    assert.equal(await page.locator('#type option[value=konaklama]').count(),0);
    assert.equal(lodgingRequests.length,0);
    if(width===390){
      await page.locator('.record-fav').first().click();
      await page.waitForFunction(()=>bookmarks.length===1);
    }
    enabled=true;await page.reload();await countCards(page,1);
    await page.locator('#province').selectOption('Kocaeli');await countCards(page,1);
    await page.locator('#explore-kind-tabs [data-kind=konaklama]').click();await countCards(page,3);
    assert.deepEqual(await page.locator('#quality-sort option').evaluateAll(os=>os.map(o=>o.value)),['az','nearest']);
    assert.equal(await page.locator('#quality-sort').inputValue(),'az');
    assert.equal(await page.locator('#min-rating-wrap').isVisible(),false);
    assert.equal(await page.locator('#min-reviews-wrap').isVisible(),false);
    assert.equal(await page.locator('.record-card').filter({hasText:'Örnek Otel'}).getByText('3 yıldız (Bakanlık)',{exact:false}).count(),1);
    assert.equal(await page.locator('.record-card').filter({hasText:'Örnek Pansiyon'}).getByText('yıldız',{exact:false}).count(),0);
    assert.equal(await page.locator('.record-card').filter({hasText:'Örnek Öğretmenevi'}).locator('a.record-map').innerText(),'Konum ara ↗');
    assert.equal(await page.locator('.record-card').filter({hasText:'Örnek Öğretmenevi'}).locator('a.record-map').getAttribute('href'),'https://www.google.com/maps/search/?api=1&query='+encodeURIComponent('Örnek Öğretmenevi, İzmit, Kocaeli, Türkiye'));
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'no horizontal scroll');
    assert.ok(await page.locator('#explore-kind-tabs [data-kind=konaklama]').evaluate(e=>e.getBoundingClientRect().height>=44));
    if(process.env.ATLAS_KONAKLAMA_SCREENSHOTS_DIR)await page.screenshot({path:require('node:path').join(process.env.ATLAS_KONAKLAMA_SCREENSHOTS_DIR,'konaklama-fixture-'+engine.name()+'-'+width+'.png')});
    if(!await page.locator('#filter-drawer').isVisible())await page.locator('#filter-toggle').click();
    await page.locator('#category').selectOption('Öğretmenevi');await countCards(page,1);
    await page.locator('#category').selectOption('');await countCards(page,3);
    await page.locator('#district').selectOption('kartepe');await countCards(page,1);
    await page.locator('#district').selectOption('');await countCards(page,3);
    if(width<1024)await page.locator('#filter-close').click();
    await page.locator('#query').fill('Pansiyon');await countCards(page,1);await page.locator('#query').fill('');await countCards(page,3);
    await page.locator('#theme-toggle').click();assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    if(engine===chromium&&width===390){
     // Approved access vs map-only vs no location. Do not send any route network calls.
     await page.locator('#explore-map').click();await page.waitForFunction(()=>streetReady);
     assert.equal(await page.evaluate(()=>streetPlaces.getLayers().length),2,'unverified point must not gain a marker');
     await page.locator('#street-close').click();
     await page.locator('.record-card').filter({hasText:'Örnek Otel'}).locator('.record-fav').click();
     await page.waitForFunction(()=>bookmarks.length===2);
     await page.reload();await countCards(page,1);await page.locator('#jump-favorites').click();
     await page.locator('#all-favs').click();await countCards(page,2);
     assert.equal(await page.locator('.record-card[data-kind=konaklama]').count(),1);
     assert.equal(await page.locator('.record-card[data-kind=lezzet]').count(),1);
     await page.locator('#jump-explore').click();
     await page.locator('#province').selectOption('Sakarya');await countCards(page,1);
     await page.locator('#explore-kind-tabs [data-kind=konaklama]').click();await countCards(page,1);
     assert.equal(await page.locator('.record-card h2').textContent(),'Örnek Apart');
     await page.locator('#province').selectOption('Kocaeli');await countCards(page,3);
     await page.evaluate(()=>{setJourneyMode(true,false);routeLines=[[project(29.93,40.769),project(29.96,40.769)]];routeLabel='Örnek rota';type.value='konaklama';province.value='Kocaeli';extraCities.clear();return load()});
     await countCards(page,1);
     assert.match(await page.locator('.record-card').innerText(),/Örnek Otel/);
     assert.equal(await page.locator('.trip-add').count(),1);
     await page.locator('.trip-add').click();await page.waitForFunction(()=>tripStops.length===1);
     assert.equal(await page.evaluate(()=>tripStops[0].kind),'konaklama');
     // Direct model guard prevents test/other event paths from selecting search-only or pin-only records.
     const invalid=await page.evaluate(({doc})=>{
      const rejects=(update)=>{const x=structuredClone(doc);update(x);try{adaptLodging([x],'Kocaeli',true);return false}catch{return true}};
      return [
        rejects(x=>x.publication_approved=false),
        rejects(x=>x.format='konaklama-atlas-integration-candidates-v2'),
        rejects(x=>x.records[0].type='diger'),rejects(x=>x.records[0].type='yurt'),
        rejects(x=>{x.records[0].type='polisevi';x.records[0].official_stars=null}),
        rejects(x=>x.records[0].reuse_approved=false),rejects(x=>x.records[0].official_stars.reuse_approved=false),
        rejects(x=>x.records[0].official_stars.matched_name='Başka tesis'),
        rejects(x=>x.records[0].official_stars.matched_address='Başka adres'),
        rejects(x=>x.records[0].official_stars.source_url='https://example.com/'),
        rejects(x=>delete x.records[0].official_stars.identity_evidence_url),
        rejects(x=>x.records[0].official_stars.identity_evidence_url=x.records[0].official_stars.source_url),
        rejects(x=>x.records[2].lat=40.7),rejects(x=>x.records[0].lat=0),
        rejects(x=>x.records[1].source_id=x.records[0].source_id),
      ];
     },{doc:doc41});assert.ok(invalid.every(Boolean),'all unsafe feed variants must fail closed');
     await page.evaluate(()=>{for(const v of rows)if(v.k==='konaklama'&&!routePointEligible(v))toggleTripStop(v)});
     assert.equal(await page.evaluate(()=>tripStops.length),1);
     tamper=true;await page.reload();await countCards(page,1);await page.locator('#province').selectOption('Kocaeli');await countCards(page,1);
     await page.locator('#explore-kind-tabs [data-kind=konaklama]').click();await page.waitForFunction(()=>!request&&$('status').textContent.includes('uyuşmuyor'));
     assert.equal(await page.locator('.record-card').count(),0);
     // A rollback must not erase schema-valid future bookmarks.
     enabled=false;await page.reload();await countCards(page,1);
     assert.equal(await page.evaluate(()=>bookmarks.length),2);
     assert.equal(await page.locator('#explore-kind-tabs [data-kind=konaklama]').isVisible(),false);
    }
    assert.deepEqual(errors,[]);
    console.log(engine.name(),width,'closed/enabled gate; list, filters, sort, theme, layout PASS');
    await context.close();
   }
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
