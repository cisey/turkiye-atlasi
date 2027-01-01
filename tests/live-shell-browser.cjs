const { chromium, webkit }=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const origin='https://cisey.github.io/turkiye-atlasi/';
async function manualThresholdCheck(page){
 if(await page.locator('#load').isVisible())await page.locator('#load').click();
 await page.locator('.record-card').first().waitFor();
 const drawer=page.locator('#filter-drawer'),wasVisible=await drawer.isVisible();
 if(!wasVisible)await page.locator('#filter-toggle').click();
 const rating=page.locator('#min-rating'),reviews=page.locator('#min-reviews');
 const originalRating=await rating.inputValue(),originalReviews=await reviews.inputValue();
 const cardCount=async n=>page.waitForFunction(n=>document.querySelectorAll('.record-card').length===n,n);
 assert.equal(await rating.getAttribute('inputmode'),'decimal');
 assert.equal(await reviews.getAttribute('inputmode'),'numeric');
 for(const input of [rating,reviews])assert.ok(await input.evaluate(e=>e.getBoundingClientRect().height>=44),'44px threshold input');
 await rating.fill('4,9');await cardCount(0);
 assert.equal(await rating.evaluate(e=>document.activeElement===e),true,'typing retains focus');
 assert.equal(await rating.inputValue(),'4,9');
 await rating.fill('5,1');assert.equal(await rating.getAttribute('aria-invalid'),'true');
 assert.ok(await page.locator('#min-rating-error').isVisible());
 assert.equal(await page.evaluate(()=>qualityThreshold('min-rating')),4.9,'invalid input leaves last valid threshold');
 await rating.fill('4.75');await cardCount(8);
 assert.equal(await rating.getAttribute('aria-invalid'),'false');
 await reviews.fill('8004');await cardCount(4);
 const snapshot=await page.evaluate(()=>snapshotView().fields);
 assert.equal(snapshot['min-rating'],'4.75');
 assert.equal(snapshot['min-reviews'],'8004');
 await reviews.fill('8004.5');assert.equal(await reviews.getAttribute('aria-invalid'),'true');
 assert.equal(await page.evaluate(()=>qualityThreshold('min-reviews')),8004);
 await reviews.fill('-5');assert.equal(await reviews.getAttribute('aria-invalid'),'true');
 await reviews.fill('');await cardCount(8);
 await rating.fill('');await cardCount(8);
 assert.equal(await page.evaluate(()=>qualityThreshold('min-rating')),0);
 assert.equal(await page.evaluate(()=>qualityThreshold('min-reviews')),0);
 // Restore original selection for all existing shell/route/favourite checks.
 await rating.fill(originalRating);await reviews.fill(originalReviews);
 await page.waitForFunction(()=>!$('min-rating-error').textContent&&!$('min-reviews-error').textContent);
 await cardCount(8);
 if(!wasVisible)await page.locator('#filter-close').click();
 assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'threshold layout overflow');
}
(async()=>{
 for(const engine of process.env.ATLAS_BROWSER_ONLY==="chromium"?[chromium]:[chromium,webkit]){
  const browser=await engine.launch(engine===chromium&&process.env.ATLAS_CHROMIUM_EXE?{executablePath:process.env.ATLAS_CHROMIUM_EXE}:{});
  try{
   for(const width of [360,390,430,1280]){
    const context=await browser.newContext({viewport:{width,height:800},serviceWorkers:'block'});
    await context.addInitScript(()=>{if(!localStorage.getItem('tema')){localStorage.setItem('tema','light');localStorage.setItem('turkiye-atlasi-tema','dark');localStorage.setItem('turkiye-atlasi:tema','dark')}});
    const page=await context.newPage(),errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    const sourceRequests=[];let defaultFailure=false,delayDefault=false;let tileScenario='all-fail',tileRequests=0;const tileZooms=new Set();
    await context.route('**/*',async route=>{
      const url=new URL(route.request().url());
      if(url.origin==='https://cisey.github.io'&&url.pathname.startsWith('/turkiye-atlasi/')){
        const file=url.pathname.slice('/turkiye-atlasi/'.length)||'index.html';
        if(['index.html','yerel-atlas.html','manifest.webmanifest','atlas-icon.svg','atlas-icon-192.png','atlas-icon-512.png'].includes(file)){
          return route.fulfill({path:file,contentType:file.endsWith('.html')?'text/html; charset=utf-8':file.endsWith('.svg')?'image/svg+xml':file.endsWith('.png')?'image/png':'application/manifest+json'});
        }
      }
      if(['vendor/leaflet.js','vendor/leaflet.css'].includes(url.pathname.replace('/turkiye-atlasi/','')))return route.fulfill({path:url.pathname.replace('/turkiye-atlasi/',''),contentType:url.pathname.endsWith('.js')?'application/javascript':'text/css'});
      // Deterministic map tiles; no external tile requests in regression.
      if(url.hostname==='tile.openstreetmap.org'){
        const zoom=url.pathname.split('/')[1];tileRequests++;
        if(tileScenario==='all-success'||(tileScenario==='partial'&&!tileZooms.has(zoom))){
          tileZooms.add(zoom);return route.fulfill({status:200,contentType:'image/png',body:Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aCioAAAAASUVORK5CYII=','base64')});
        }
        return route.abort();
      }
      if(url.hostname==='raw.githubusercontent.com')sourceRequests.push(url.pathname);
      if(url.hostname==='raw.githubusercontent.com'&&url.pathname.includes('/yemek/')&&/\/data\/iller\/[^/]+\.json$/.test(url.pathname)){if(delayDefault)await new Promise(resolve=>setTimeout(resolve,1000));if(defaultFailure)return route.fulfill({status:503,headers:{'access-control-allow-origin':'*'}});const il=decodeURIComponent(url.pathname.split('/').pop().replace('.json',''));return route.fulfill({json:{schema_version:2,il,I:Array.from({length:8},(_,i)=>({id:'test-'+i,n:'Örnek kebap '+i,c:i%2?'Şahinbey':'Şehitkamil',t:i%2?'Kebapçı':'Lokanta',S:i%2?'Döner & Kebap':'Ev yemekleri',p:4.8,y:8000+i,e:37.05+i*.002,b:37.38+i*.002,...(i===0?{}:{l:'https://www.google.com/maps?cid=12345'})}))},headers:{'access-control-allow-origin':'*'}})}
      if(url.hostname==='raw.githubusercontent.com'&&url.pathname.includes('/yemek/')&&url.pathname.endsWith('/data/ilce_listesi.json'))return route.fulfill({json:{rehberler:[{il:'Sakarya',ilce:'Geyve',merkez:[40.51317,30.29466]},{il:'Kocaeli',ilce:'İzmit',merkez:[40.76903,29.94231]}]},headers:{'access-control-allow-origin':'*'}});
      if(url.hostname==='raw.githubusercontent.com'&&url.pathname.includes('/gezi/'))return route.fulfill({json:[{id:'gezi-test',city:'Gaziantep',district:'Şahinbey',name:'Örnek müze',tur:'Müze',lat:37.1,lon:37.4,google_puan:4.8,google_oy:400,google_cid:'12345'}],headers:{'access-control-allow-origin':'*'}});
      return route.abort();
    });
    await page.goto(origin);
    await page.waitForURL('**/yerel-atlas.html');
    await page.locator('#jump-explore').waitFor({state:'visible'});

    assert.equal(await page.locator('html').getAttribute('data-tema'),'light','shared Atlas theme beats former Turkey preferences');
    const expected=width>=1024?'desktop':'mobile';
    assert.equal(await page.locator('html').getAttribute('data-layout'),expected);
    assert.equal(await page.locator('#layout-'+expected).getAttribute('aria-pressed'),'true');
    await page.waitForFunction(()=>active==='lezzet'&&!request&&rows.length===8);
    assert.equal(await page.locator('#province').inputValue(),'Gaziantep');
    assert.deepEqual(await page.locator('#district option').allTextContents(),['Tüm ilçeler','Şahinbey','Şehitkamil']);
    assert.ok(await page.locator('#category option').count()>1);
    assert.equal(await page.locator('#district').isEnabled(),true);
    assert.equal(await page.locator('#category').isEnabled(),true);
    assert.equal(await page.locator('#load').isVisible(),false);
    assert.equal(sourceRequests.length,1);
    assert.match(sourceRequests[0],/\/yemek\/.*\/data\/iller\/Gaziantep.json$/);
    console.log(engine.name()+' '+width+' cold-start automatic filters PASS');
    if(width===390){
     // Fresh reload under saved desktop preference, then slow first request and recovery.
     await page.evaluate(()=>localStorage.setItem('turkiye-atlasi-layout-v1','desktop'));
     defaultFailure=true;delayDefault=true;
     await page.reload();
     await page.waitForFunction(()=>request!==null);
     assert.equal(await page.locator('#district').isDisabled(),true);
     assert.equal(await page.locator('#category').isDisabled(),true);
     assert.equal(await page.locator('html').getAttribute('data-layout-choice'),'desktop');
     await page.waitForFunction(()=>!request&&$('status').textContent.includes('Veri açılamadı'));
     assert.equal(await page.locator('#load').isVisible(),true);
     assert.equal(await page.locator('#district').isEnabled(),true);
     defaultFailure=false;delayDefault=false;
     await page.locator('#load').click();
     await page.waitForFunction(()=>active==='lezzet'&&!request&&rows.length===8);
     assert.equal(await page.locator('#district option').count(),3);
     assert.ok(await page.locator('#category option').count()>1);
     console.log(engine.name()+' 390 forced desktop slow/failure/retry PASS');
    }
    await manualThresholdCheck(page);
    console.log(engine.name()+' '+width+' manual quality thresholds PASS');
    if(width===1280){
     if(await page.locator('#load').isVisible())await page.locator('#load').click();await page.locator('.record-card').first().waitFor();
     assert.ok(await page.locator('main').evaluate(e=>e.getBoundingClientRect().width>850),'desktop must use available width');
     assert.ok(await page.locator('#cards').evaluate(e=>getComputedStyle(e).gridTemplateColumns.split(' ').length>=2),'desktop cards must use multiple columns');
     assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'desktop overflow');
     await page.locator('#explore-map').click();await page.waitForFunction(()=>streetReady);
     assert.equal(await page.locator('#app').getAttribute('data-view'),'explore','first load must use the Explore grid');
     assert.ok(await page.evaluate(()=>{
      const map=$('street-panel').getBoundingClientRect(),cards=$('cards').getBoundingClientRect(),filter=$('filter-drawer').getBoundingClientRect(),leaf=$('map').getBoundingClientRect();
      return getComputedStyle($('app')).display==='grid'&&filter.right<cards.left&&map.bottom<=cards.top&&Math.abs(map.left-cards.left)<1&&Math.abs(map.width-cards.width)<1&&leaf.height>=260&&map.right<=innerWidth;
     }),'approved desktop map above results in the content column, filter beside results');
     await page.locator('#layout-mobile').click();
     assert.equal(await page.locator('html').getAttribute('data-layout'),'mobile');
     assert.ok(await page.locator('main').evaluate(e=>e.getBoundingClientRect().width<=850));
     assert.equal(await page.locator('#street-panel').isVisible(),true,'switch must not close map');
     await page.reload();
     assert.equal(await page.locator('html').getAttribute('data-layout'),'mobile');
     await page.locator('#layout-desktop').click();
     assert.equal(await page.locator('html').getAttribute('data-layout'),'desktop');
     await page.setViewportSize({width:390,height:800});
     await page.waitForFunction(()=>document.documentElement.dataset.layout==='mobile');
     assert.equal(await page.locator('html').getAttribute('data-layout-choice'),'desktop');
     assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'forced desktop narrow overflow');
     await page.reload();
     assert.equal(await page.locator('html').getAttribute('data-layout-choice'),'desktop');
     assert.equal(await page.locator('html').getAttribute('data-layout'),'mobile');
     if(await page.locator('#load').isVisible())await page.locator('#load').click();await page.locator('.record-card').first().waitFor();
     const cardHeight=()=>page.locator('.record-card').first().evaluate(e=>e.getBoundingClientRect().height);
     const desktopNarrow=await cardHeight();
     await page.setViewportSize({width:1280,height:800});await page.waitForFunction(()=>document.documentElement.dataset.layout==='desktop');
     assert.equal(await page.locator('#layout-desktop').getAttribute('aria-pressed'),'true');
     await page.setViewportSize({width:390,height:800});await page.waitForFunction(()=>document.documentElement.dataset.layout==='mobile');
     await page.locator('#layout-mobile').click();
     assert.equal(await page.locator('html').getAttribute('data-layout'),'mobile');
     const mobileNarrow=await cardHeight();
     assert.ok(mobileNarrow<=84,'mobile short card must be compact');
     assert.ok(Math.abs(mobileNarrow-desktopNarrow)<=1,'narrow desktop/mobile card density must match');
     console.log(engine.name()+' 1280 desktop / narrow layout density PASS');
     continue;
    }
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'mobile overflow');
    await page.locator('#theme-toggle').click();
    const theme=await page.locator('html').getAttribute('data-tema');
    assert.equal(theme,'dark');assert.equal(await page.evaluate(()=>localStorage.getItem('tema')),theme);
    await page.reload();
    await page.locator('#jump-explore').waitFor({state:'visible'});
    assert.equal(await page.locator('html').getAttribute('data-tema'),theme);
    if(engine===chromium&&width===390){
     if(await page.locator('#load').isVisible())await page.locator('#load').click();await page.locator('.record-card').first().waitFor();
     assert.equal(await page.locator('#type').inputValue(),'lezzet');
     const sortValues=()=>page.locator('#quality-sort option').evaluateAll(opts=>opts.map(o=>o.value));
     assert.deepEqual(await sortValues(),['trusted','nearest','rating','reviews']);
     assert.equal(await page.locator('#quality-sort').inputValue(),'trusted');
     const choices=await page.evaluate(()=>Object.fromEntries(['gezi','charge','fuel','all'].map(k=>[k,sortOptions(k).map(x=>x[0])])));
     assert.deepEqual(choices.gezi,['default','nearest','rating','reviews']);
     assert.deepEqual(choices.charge,['az','nearest']);
     assert.deepEqual(choices.fuel,['nearest','az']);
     assert.deepEqual(choices.all,['default','nearest','rating','reviews','az','source']);
     const station=await page.evaluate(()=>{const original=active;syncSortOptions('charge');const value=$('quality-sort').value,options=[...$('quality-sort').options].map(o=>o.value);syncSortOptions(original);return {value,options}});
     assert.deepEqual(station,{value:'az',options:['az','nearest']});
     assert.equal(await page.evaluate(()=>defaultQualitySort('charge',false)),'az');
     assert.equal(await page.evaluate(()=>defaultQualitySort('charge',true)),'default');
     assert.ok(await page.evaluate(()=>sortOptions('lezzet',true).some(x=>x[0]==='best-food')));
     assert.equal(await page.locator('#load').isVisible(),false);
     assert.equal(await page.locator('#filter-drawer').isVisible(),false);
     assert.equal(await page.locator('.record-badge').count(),8);
     assert.ok(await page.locator('.record-card').first().evaluate(e=>e.getBoundingClientRect().top<330),'first card too far down');
     assert.ok(await page.locator('.record-card').first().evaluate(e=>e.getBoundingClientRect().height<=84),'mobile short card too tall');
     for(const control of ['.record-fav','.record-map'])assert.ok(await page.locator(control).first().evaluate(e=>{const r=e.getBoundingClientRect();return r.height>=44&&r.width>=44}),'44px touch target too small');
     assert.equal(await page.locator('.record-map.coordinate-only').textContent(),'Yaklaşık ↗');
     assert.ok(await page.locator('.record-map:not(.coordinate-only)').first().getAttribute('href')==='https://www.google.com/maps?cid=12345');
     await page.locator('#filter-toggle').click();await page.locator('#min-rating').fill('4,9');
     await page.waitForFunction(()=>document.querySelectorAll('.record-card').length===0);
     await page.locator('#active-filters button').filter({hasText:'4,9+'}).click();
     await page.locator('#query').fill('örnek');
     await page.locator('#active-filters button').filter({hasText:'Ara: örnek'}).waitFor();
     await page.locator('#active-filters .filter-chip-reset').click();
     assert.equal(await page.locator('#query').inputValue(),'');
     assert.equal(await page.locator('#min-rating').inputValue(),'');
     assert.equal(await page.locator('#min-reviews').inputValue(),'');
     assert.equal(await page.locator('#active-filters button').count(),0);

     if(await page.locator('#load').isVisible())await page.locator('#load').click();await page.locator('.record-card').first().waitFor();
     await page.locator('#filter-toggle').click();
     await page.locator('#province').selectOption('Sakarya');await page.waitForFunction(()=>active==='lezzet'&&rows[0]?.p==='Sakarya');
     await page.locator('#province').selectOption('Gaziantep');await page.waitForFunction(()=>active==='lezzet'&&rows[0]?.p==='Gaziantep');
     await page.locator('#explore-kind-tabs button[data-kind=gezi]').click();await page.waitForFunction(()=>active==='gezi');
     await page.locator('#explore-kind-tabs button[data-kind=lezzet]').click();await page.waitForFunction(()=>active==='lezzet');
     assert.equal(await page.locator('#map-toggle, #map-panel, #plot').count(),0,'Explore must not render a duplicate coordinate diagram');
     await page.locator('#explore-map').click();await page.waitForFunction(()=>streetReady);
     assert.equal(await page.locator('#street-frame iframe').count(),0);
     assert.equal(await page.locator('#map.leaflet-container').count(),1);
     await page.waitForFunction(()=>{const layer=Object.values(streetMap._layers).find(v=>v instanceof L.TileLayer);return layer&&!layer.isLoading()});
     const warning=page.locator('#street-tile-warning');
     assert.ok(tileRequests>0&&await warning.isVisible(),'total tile failure must be visible');
     assert.match(await warning.textContent(),/Harita zemini yüklenemedi/);
     await page.locator('#street-close').click();await page.locator('#street-panel').waitFor({state:'hidden'});
     for(const scenario of ['partial','all-success']){
      tileScenario=scenario;tileRequests=0;tileZooms.clear();
      await page.locator('#explore-map').click();await page.waitForFunction(()=>streetReady);
      await page.waitForFunction(()=>{const layer=Object.values(streetMap._layers).find(v=>v instanceof L.TileLayer);return layer&&!layer.isLoading()});
      assert.ok(tileRequests>1,'fixture must request multiple tiles');
      if(scenario==='partial'){
       assert.ok(await page.locator('.leaflet-tile-loaded').count()>0,'partial fixture must include a successful tile');
       assert.ok(await warning.isVisible(),'partial tile failure must remain visible');
       assert.match(await warning.textContent(),/Harita zemininin bir kısmı yüklenemedi/);
       tileScenario='all-success';await page.evaluate(()=>streetMap.setZoom(streetMap.getZoom()+1));
       await page.waitForFunction(()=>{const layer=Object.values(streetMap._layers).find(v=>v instanceof L.TileLayer);return layer&&!layer.isLoading()});
       await warning.waitFor({state:'hidden'});
      }else{
       assert.equal(await warning.isVisible(),false,'successful tiles must clear warning');
       assert.equal(await warning.textContent(),'');
      }
      await page.locator('#street-close').click();await page.locator('#street-panel').waitFor({state:'hidden'});
     }
     console.log('chromium 390 map total failure / partial failure / all success PASS');
     await page.locator('.record-fav').first().click();await page.waitForFunction(()=>bookmarks.length===1);
     await page.locator('#jump-favorites').click();await page.waitForFunction(()=>onlyFavorites&&active==='all');
     assert.equal(await page.locator('#explore-controls').isVisible(),false);
     assert.equal(await page.locator('#route-tools').isVisible(),false);
     assert.equal(await page.locator('.record-card').count(),1);
     await page.locator('#jump-explore').click();await page.waitForFunction(()=>active==='lezzet'&&!onlyFavorites);
     assert.equal(await page.locator('.record-card').count(),8);
     await page.evaluate(()=>mutateFavorites(()=>[]));
     assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'compact mobile overflow');
    }
    // Deterministic route fixture, no external requests or real navigation claim.
    await page.locator('#jump-route').click();
    // Typed place names need an explicit user selection, not coordinate-format guidance.
    if(width===390){
      await page.locator('#route-build').click();
      assert.equal(await page.locator('#route-status').textContent(),'Başlangıç için bir yer ara veya haritadan seç.');
      await page.locator('#start-name').fill('Geyve');
      await page.locator('#start-suggestions button').filter({hasText:'Geyve, Sakarya'}).waitFor();
      await page.locator('#route-build').click();
      assert.match(await page.locator('#route-status').textContent(),/^Başlangıç yerini.*önerilerden seç/);
      await page.locator('#start-suggestions button').filter({hasText:'Geyve, Sakarya'}).click();
      await page.locator('#route-build').click();
      assert.equal(await page.locator('#route-status').textContent(),'Varış için bir yer ara veya haritadan seç.');
      await page.locator('#end-name').fill('İzmit');
      await page.locator('#end-suggestions button').filter({hasText:'İzmit, Kocaeli'}).waitFor();
      await page.locator('#route-build').click();
      assert.match(await page.locator('#route-status').textContent(),/^Varış yerini.*önerilerden seç/);
      assert.equal(await page.evaluate(()=>lastRouteRequest),0,'unselected names must not trigger OSRM');
      await page.evaluate(()=>buildRoute(true));
      assert.equal(await page.locator('#route-status').textContent(),'Enlem, boylam biçiminde iki sayı gir.');
      await page.locator('#route-clear').click();
      console.log(engine.name()+' 390 route input guidance PASS');
    }
    await page.evaluate(()=>{
      routeLines=[[project(30,40),project(30.1,40.1)]]; rows=[{k:'gezi',p:'Sakarya',d:'Geyve',cat:'Müze',name:'Test durağı',lat:40.05,lon:30.05,rating:4.5,reviews:100,visitMin:30}];active='gezi';
      tripStops=[{key:'fixture',kind:'gezi',name:'Test durağı',lat:40.05,lon:30.05,along:5,plannedMin:30}];
      updateRoute();show();
    });
    assert.equal(await page.locator('#trip-stops-title').textContent(),'Duraklarım (1)');
    await page.evaluate(()=>{pendingTripFilters={fields:{'min-rating':'4.25','min-reviews':'75'}};show()});
    assert.equal(await page.locator('#min-rating').inputValue(),'4,25');
    assert.equal(await page.locator('#min-reviews').inputValue(),'75');
    await page.locator('#jump-explore').click();
    await page.locator('#jump-favorites').click();
    await page.locator('#jump-route').click();
    assert.equal(await page.locator('#trip-stops-title').textContent(),'Duraklarım (1)');
    assert.equal(await page.evaluate(()=>!!routeLines),true);
    // Trip storage regression, one existing Chromium fixture; no public service calls.
    if(engine===chromium&&width===360){
     await page.evaluate(()=>{if(!storeTrip())throw Error('Initial active save failed')});
     const beforeReload=await page.evaluate(()=>localStorage.getItem(TRIPKEY));
     await page.reload();
     await page.locator('#jump-explore').waitFor({state:'visible'});
     assert.equal(await page.locator('#jump-explore').getAttribute('aria-pressed'),'true');
     assert.equal(await page.locator('#route-tools').isVisible(),false);
     assert.equal(await page.evaluate(()=>localStorage.getItem(TRIPKEY)),beforeReload);
     await page.locator('#jump-route').click();
     await page.locator('#trip-stops-title').waitFor({state:'visible'});
     assert.equal(await page.locator('#trip-stops-title').textContent(),'Duraklarım (1)');
     assert.equal(await page.evaluate(()=>tripStops[0].plannedMin),30);
     const initialRaw=await page.evaluate(()=>localStorage.getItem(TRIPKEY));
     const second=await context.newPage();
     second.on('pageerror',e=>errors.push(e.message));
     await second.goto(origin);
     await second.waitForURL('**/yerel-atlas.html');
     await second.locator('#jump-explore').waitFor({state:'visible'});
     assert.equal(await second.locator('#jump-explore').getAttribute('aria-pressed'),'true');
     await second.locator('#jump-route').click();
     await second.locator('#trip-stops-title').waitFor({state:'visible'});
     assert.equal(await second.evaluate(()=>localStorage.getItem(TRIPKEY)),initialRaw,'Opening a second tab must not rewrite the active plan');
     const save=async(p,name)=>{
      await p.locator('#saved-trips > summary').evaluate(el=>{el.parentElement.open=true});
      await p.locator('#trip-name').fill(name);
      await p.locator('#trip-save').click();
      await p.waitForFunction(n=>JSON.parse(localStorage.getItem('atlas-saved-trips-v1')||'[]').some(x=>x.name===n),name);
     };
     await save(page,'Sekme A');await save(second,'Sekme B');
     assert.deepEqual(await page.evaluate(()=>JSON.parse(localStorage.getItem(TRIPLIST)).map(x=>x.name).sort()),['Sekme A','Sekme B']);
     assert.equal(await page.evaluate(()=>{tripStops[0].plannedMin=42;return storeTrip()}),true,'First tab can still save after another tab opens');
     await second.waitForFunction(()=>activeConflict);
     assert.equal(await second.evaluate(()=>{tripStops[0].plannedMin=15;return storeTrip()}),false);
     assert.equal(await page.evaluate(()=>JSON.parse(localStorage.getItem(TRIPKEY)).stops[0].plannedMin),42);
     await page.evaluate(()=>{const a=JSON.parse(localStorage.getItem(TRIPLIST));a.push({name:'Bozuk',plan:{version:0}});localStorage.setItem(TRIPLIST,JSON.stringify(a));refreshTripList()});
     await page.reload();
     await page.locator('#jump-explore').waitFor({state:'visible'});
     await page.locator('#jump-route').click();
     await page.locator('#trip-stops-title').waitFor({state:'visible'});
     assert.equal(await page.locator('#saved-trip-list .saved-trip-row').count(),2);
     assert.match(await page.locator('#trip-list-warning').textContent(),/1 bozuk/);
     await save(page,'Sekme C');
     assert.equal(await page.evaluate(()=>JSON.parse(localStorage.getItem(TRIPLIST)).length),4);
     const downloadPromise=page.waitForEvent('download');
     await page.locator('#trip-export').click();
     const download=await downloadPromise;
     const backup=JSON.parse(fs.readFileSync(await download.path(),'utf8'));
     assert.equal(backup.format,'atlas-trip-backup-v1');
     assert.equal(JSON.parse(backup.listRaw).length,4);
     await page.locator('#trip-import').setInputFiles({name:'backup.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(backup))});
     await page.waitForFunction(()=>JSON.parse(localStorage.getItem(TRIPLIST)).some(x=>x.name==='Sekme A (2)'));
     assert.equal(await page.evaluate(()=>JSON.parse(localStorage.getItem(TRIPLIST)).filter(x=>x.name==='Bozuk').length),1);
     // Same origin, two tabs: explicitly simulate stale UI snapshots and simultaneous writes.
     const ref=(id)=>['gezi','Sakarya','d'.repeat(40),id];
     const a=ref('fav-A'),b=ref('fav-B'),d=ref('fav-D');
     await Promise.all([page,second].map(p=>p.evaluate(()=>{pinnedLoad=true;bookmarks=[]})));
     const add=(p,ref)=>p.evaluate(ref=>toggleFavorite({ref},false),ref);
     assert.deepEqual(await Promise.all([add(page,a),add(second,b)]),[true,true]);
     const disk=()=>page.evaluate(()=>JSON.parse(localStorage.getItem(FKEY)).refs.map(r=>r[3]).sort());
     const converge=expected=>Promise.all([page,second].map(p=>p.waitForFunction(want=>{
      const ids=refs=>JSON.stringify(refs.map(r=>r[3]).sort());
      return ids(JSON.parse(localStorage.getItem(FKEY)||'{"refs":[]}').refs)===JSON.stringify(want)&&ids(bookmarks)===JSON.stringify(want);
     },expected)));
     await converge(['fav-A','fav-B']);assert.deepEqual(await disk(),['fav-A','fav-B']);
     assert.equal(await page.locator('#jump-favorites').textContent(),'Favoriler (2)');
     assert.deepEqual(await Promise.all([page.evaluate(ref=>toggleFavorite({ref},true),a),add(second,d)]),[true,true]);
     await converge(['fav-B','fav-D']);assert.deepEqual(await disk(),['fav-B','fav-D']);
     const favBackup={format:'atlas-local-bookmarks-v1',refs:[a,b]};
     await page.locator('#import-favs').setInputFiles({name:'favorites.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(favBackup))});
     await page.waitForFunction(()=>JSON.parse(localStorage.getItem(FKEY)).refs.length===3);
     assert.deepEqual(await disk(),['fav-A','fav-B','fav-D']);
     await page.reload();
     await page.waitForFunction(()=>bookmarks.length===3);
     await page.evaluate(()=>localStorage.setItem(FKEY,'broken-json'));
     page.once('dialog',dialog=>dialog.accept());
     assert.equal(await page.evaluate(ref=>mutateFavorites(current=>[...current,ref]),a),false);
     assert.equal(await page.evaluate(()=>localStorage.getItem(FKEY)),'broken-json');
     await second.close();
    }
    assert.deepEqual(errors,[]);
    await context.close();
    console.log(engine.name(),width,'live shell fixture PASS');
   }
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
