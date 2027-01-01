const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const origin='https://cisey.github.io/turkiye-atlasi/';
const A=[[30,40],[30.1,40]], B=[[37.38,37.05],[37.49,37.05]];
const line=coordinates=>({type:'LineString',coordinates});
const multi=coordinates=>({type:'MultiLineString',coordinates});
const gap=multi([A,B]);
const contiguous=multi([[B[0],[37.43,37.05]],[[37.43001,37.05],B[1]]]);
const badOrder=multi([[B[0],[37.43,37.05]],[B[1],[37.43,37.05]]]);
const gpx=parts=>'<gpx version="1.1" xmlns="http://www.topografix.com/GPX/1/1"><trk>'+parts.map(l=>'<trkseg>'+l.map(([x,y])=>'<trkpt lat="'+y+'" lon="'+x+'"/>').join('')+'</trkseg>').join('')+'</trk></gpx>';
const snapshot=page=>page.evaluate(()=>{const {at,...p}=collectTrip();return JSON.stringify(p)});
async function fixture(context,requests){
 await context.route('**/*',async route=>{
  const url=new URL(route.request().url());
  if(url.origin==='https://cisey.github.io'&&url.pathname.startsWith('/turkiye-atlasi/')){
   const file=url.pathname.slice('/turkiye-atlasi/'.length)||'index.html';
   if(['index.html','yerel-atlas.html','manifest.webmanifest','atlas-icon.svg','atlas-icon-192.png','atlas-icon-512.png','vendor/leaflet.js','vendor/leaflet.css','css/ortak.css'].includes(file))
    return route.fulfill({path:file,contentType:file.endsWith('.html')?'text/html; charset=utf-8':file.endsWith('.js')?'application/javascript':file.endsWith('.css')?'text/css':file.endsWith('.svg')?'image/svg+xml':file.endsWith('.png')?'image/png':'application/manifest+json'});
  }
  if(url.hostname==='router.project-osrm.org'){
   const coords=decodeURIComponent(url.pathname.split('/').at(-1)).split(';').map(p=>p.split(',').map(Number));
   requests.push(coords);
   return route.fulfill({json:{code:'Ok',waypoints:coords.map(location=>({distance:0,location})),routes:[{distance:10000,duration:600,geometry:line(coords),legs:[]}]},headers:{'access-control-allow-origin':'*'}});
  }
  if(url.hostname==='raw.githubusercontent.com'&&url.pathname.includes('/yemek/')&&/\/data\/iller\/[^/]+\.json$/.test(url.pathname)){
   const il=decodeURIComponent(url.pathname.split('/').pop().replace('.json',''));
   return route.fulfill({json:{schema_version:2,il,I:[{id:'synthetic-food',n:'Örnek yemek',c:'Merkez',t:'Kebapçı',S:'Döner & Kebap',p:4.8,y:100,e:37.05,b:37.38}]},headers:{'access-control-allow-origin':'*'}});
  }
  if(url.hostname==='raw.githubusercontent.com'&&url.pathname.includes('/yemek/')&&url.pathname.endsWith('ilce_listesi.json'))return route.fulfill({json:{rehberler:[]},headers:{'access-control-allow-origin':'*'}});
  // Nothing else (including maps tiles, geographic boundaries or real route services) leaves this browser.
  return route.abort();
 });
}
async function openPage(context){
 const page=await context.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto(origin);await page.waitForURL('**/yerel-atlas.html');
 await page.locator('#jump-explore').waitFor({state:'visible'});
 return {page,errors};
}
async function about(page){
 if(await page.locator('#about-view').isVisible())return;
 await page.locator('#menu-open').click();await page.locator('#about-link').click();
 const details=page.locator('details:has(> #route-file)');if(!await details.evaluate(e=>e.open))await details.locator('> summary').click();
}
async function importFile(page,doc,name='route.geojson',success=true){
 await about(page);
 await page.locator('#route-file').setInputFiles({name,mimeType:name.endsWith('.gpx')?'application/gpx+xml':'application/geo+json',buffer:Buffer.from(typeof doc==='string'?doc:JSON.stringify(doc))});
 if(success)await page.waitForFunction(()=>!document.getElementById('app').hidden&&routeLabel==='İçe aktarılan rota');
 else await page.locator('#route-file-note').waitFor({state:'visible'});
}
async function closeAbout(page){if(await page.locator('#about-view').isVisible())await page.locator('#about-back').click()}
async function endpointCheck(page,expected){
 assert.deepEqual(await page.evaluate(()=>tripEndpoints()),expected);
 const plan=await page.evaluate(()=>collectTrip());
 assert.equal(plan.endpointSource,'file');assert.deepEqual(plan.importedEndpoints,expected);
 assert.equal(plan.startName,'Dosya başlangıcı');assert.equal(plan.endName,'Dosya varışı');
 assert.equal(plan.start,expected[0][1].toFixed(6)+', '+expected[0][0].toFixed(6));
 assert.equal(plan.end,expected[1][1].toFixed(6)+', '+expected[1][0].toFixed(6));
 const u=new URL(await page.locator('#route-external a').getAttribute('href'));
 assert.equal(u.searchParams.get('origin'),expected[0].slice().reverse().join(','));
 assert.equal(u.searchParams.get('destination'),expected[1].slice().reverse().join(','));
 assert.match(await page.locator('#start-selected').textContent(),/rota çizgisinden/);
 assert.match(await page.locator('#end-selected').textContent(),/rota çizgisinden/);
 const markers=await page.evaluate(()=>{
  if(!streetReady)return null;
  return streetLayer.getLayers().filter(l=>l.getTooltip?.()).map(l=>[l.getLatLng().lng,l.getLatLng().lat]);
 });
 if(markers)assert.deepEqual(markers,expected);
}
async function save(page,name){
 await page.locator('#saved-trips > summary').evaluate(el=>el.parentElement.open=true);
 await page.locator('#trip-name').fill(name);await page.locator('#trip-save').click();
 await page.waitForFunction(n=>JSON.parse(localStorage.getItem(TRIPLIST)||'[]').some(x=>x.name===n),name);
}
(async()=>{
 const browser=await chromium.launch(process.env.ATLAS_CHROMIUM_EXE?{executablePath:process.env.ATLAS_CHROMIUM_EXE}:{});
 try{
  for(const width of [390,1366]){
   const context=await browser.newContext({viewport:{width,height:840},serviceWorkers:'block'}),requests=[];
   try{
    await fixture(context,requests);let {page,errors}=await openPage(context);
    await page.locator('#jump-route').click();
    await page.evaluate(()=>{setNamedEndpoint('start',[40,30],'Eski A');setNamedEndpoint('end',[40,30.1],'Eski B')});
    await page.locator('#route-build').click();await page.waitForFunction(()=>!!routeLines&&!routeRequest);
    assert.deepEqual(requests.at(-1),A);
    await save(page,'Eski rota A');
    const favRaw=await page.evaluate(async()=>{
     await mutateFavorites(()=>[['gezi','Sakarya',revision('gezi'),'synthetic-fav']]);return localStorage.getItem(FKEY);
    });
    await importFile(page,line(B));await endpointCheck(page,B);
    assert.equal(await page.evaluate(()=>tripStops.length),0);assert.equal(await page.evaluate(()=>routeAlternatives.length),0);
    // Exact audit repro: add B stop; navigation and actual mocked OSRM request must use B, not old A.
    await page.evaluate(()=>toggleTripStop({k:'fuel',p:'Gaziantep',d:'Şahinbey',cat:'Örnek',name:'Kurgusal istasyon',lon:37.40,lat:37.05,routeAlong:1,routeKm:0}));
    let nav=new URL(await page.locator('#trip-navigation a').getAttribute('href'));
    assert.equal(nav.searchParams.get('origin'),'37.05,37.38');assert.equal(nav.searchParams.get('destination'),'37.05,37.49');
    await page.locator('#trip-stops > summary').evaluate(el=>{el.parentElement.open=true});
    await page.evaluate(()=>lastRouteRequest=0);await page.locator('#trip-recalculate').click();
    await page.waitForFunction(()=>!tripBusy&&tripApplied===tripSignature());
    assert.deepEqual(requests.at(-1),[B[0],[37.4,37.05],B[1]]);
    await endpointCheck(page,B);await save(page,'Rota B');
    assert.equal(await page.evaluate(()=>storeTrip()),true);
    await page.reload();await page.locator('#jump-explore').waitFor({state:'visible'});
    await page.locator('#jump-route').click();await endpointCheck(page,B);
    assert.equal(await page.evaluate(()=>tripStops.length),1);
    // A bad file and an empty picker do not mutate the current plan or its saved copy.
    const before=await snapshot(page),disk=await page.evaluate(()=>localStorage.getItem(TRIPLIST));
    await importFile(page,gap,'gap.geojson',false);
    assert.match(await page.locator('#route-file-note').textContent(),/kopuk veya yanlış sırada.*Önceki rota korunuyor/);
    assert.equal(await snapshot(page),before);assert.equal(await page.evaluate(()=>localStorage.getItem(TRIPLIST)),disk);assert.ok(await page.locator('#route-file-note').isVisible());
    await page.locator('#route-file').setInputFiles([]);assert.equal(await snapshot(page),before);
    await closeAbout(page);await endpointCheck(page,B);
    await importFile(page,'{bad JSON','invalid.geojson',false);assert.equal(await snapshot(page),before);await closeAbout(page);
    // A genuinely continuous multipart file is accepted (small rounding seam snapped), wrong direction rejected.
    await importFile(page,contiguous);await endpointCheck(page,B);
    const measures=await page.evaluate(()=>{
      const grid=routeGrid(routeLines,1),hit=nearest(grid,37.45,37.05,1);
      return {lines:routeLines.length,join:JSON.stringify(routeLines[0].at(-1))===JSON.stringify(routeLines[1][0]),km:continuousRoute(routeLines),along:hit.along};
    });
    assert.equal(measures.lines,2);assert.equal(measures.join,true);assert.ok(measures.km>9&&measures.km<10&&measures.along>5);
    assert.match(await page.evaluate(()=>journeyFuelRoute({})),/yaklaşık toplam: 9,/);
    await importFile(page,badOrder,'order.geojson',false);assert.match(await page.locator('#route-file-note').textContent(),/kopuk veya yanlış sırada/);
    await closeAbout(page);
    await importFile(page,gpx([A,B]),'gap.gpx',false);assert.match(await page.locator('#route-file-note').textContent(),/kopuk veya yanlış sırada/);await closeAbout(page);
    await importFile(page,gpx([[B[1],[37.43,37.05]],[[37.43,37.05],B[0]]]),'reverse.gpx');
    await endpointCheck(page,[B[1],B[0]]);
    // Legacy import (no provenance) with stale names and inputs is repaired from its stored geometry.
    await page.evaluate(()=>{const p=collectTrip();delete p.endpointSource;delete p.importedEndpoints;p.start='40, 30';p.end='40, 30.1';p.startName='Eski A';p.endName='Eski B';restoreTrip(p)});
    await endpointCheck(page,[B[1],B[0]]);
    await page.reload();await page.locator('#jump-explore').waitFor({state:'visible'});await page.locator('#jump-route').click();await endpointCheck(page,[B[1],B[0]]);
    await page.locator('#saved-trips > summary').evaluate(el=>el.parentElement.open=true);page.once('dialog',d=>d.accept());await page.locator('#saved-trip-list button').filter({hasText:'Rota B'}).click();await endpointCheck(page,B);
    await page.locator('#route-clear').click();
    assert.equal(await page.evaluate(()=>routeLines),null);assert.equal(await page.evaluate(()=>importedEndpoints),null);
    assert.equal(await page.evaluate(()=>collectTrip().endpointSource),'selected');
    // Import after favorite view and after an outstanding name debounce.
    await page.locator('#jump-favorites').click();await importFile(page,line(B));await endpointCheck(page,B);
    await page.locator('#start-name').fill('Eski arama');await importFile(page,line(A));await page.waitForTimeout(400);await endpointCheck(page,A);
    await page.locator('#jump-favorites').click();assert.equal(await page.evaluate(()=>localStorage.getItem(FKEY)),favRaw);
    await page.locator('#jump-route').click();await endpointCheck(page,A);
    // Hold native geolocation callbacks in a synthetic queue. A/B imports share labels:
    // neither stale success nor stale error may replace the new plan or a newer GPS UI state.
    await page.evaluate(()=>{
      window.heldGPS=[];
      Object.defineProperty(navigator.geolocation,'getCurrentPosition',{configurable:true,value:(ok,err)=>window.heldGPS.push({ok,err})});
    });
    await page.locator('#route-gps').click();await page.waitForFunction(()=>heldGPS.length===1);
    await importFile(page,line(B));await endpointCheck(page,B);
    assert.equal(await page.locator('#route-gps').isDisabled(),false);
    await page.locator('#route-gps').click();await page.waitForFunction(()=>heldGPS.length===2);
    await page.evaluate(()=>heldGPS[0].ok({coords:{latitude:40.05,longitude:30.05}}));
    assert.deepEqual(await page.evaluate(()=>tripEndpoints()),B);
    assert.equal(await page.locator('#route-gps').isDisabled(),true);
    assert.match(await page.locator('#start-selected').textContent(),/Konum alınıyor/);
    await importFile(page,line(A));await endpointCheck(page,A);
    await page.evaluate(()=>heldGPS[1].err({code:1,message:'Synthetic denied'}));
    await endpointCheck(page,A);assert.equal(await page.locator('#route-gps').isDisabled(),false);
    // Current GPS remains usable, not just ignored unconditionally.
    await page.locator('#route-gps').click();await page.waitForFunction(()=>heldGPS.length===3);
    await page.evaluate(()=>heldGPS[2].ok({coords:{latitude:40.05,longitude:30.05}}));
    assert.equal(await page.evaluate(()=>routeLines),null);
    assert.equal(await page.evaluate(()=>importedEndpoints),null);
    assert.equal(await page.locator('#start-name').inputValue(),'Mevcut konumum');
    assert.equal(await page.locator('#route-start').inputValue(),'40.050000, 30.050000');
    await page.locator('#route-gps').click();await page.waitForFunction(()=>heldGPS.length===4);
    const errorText=await page.evaluate(()=>{const e={code:1,message:'Synthetic denied'};heldGPS[3].err(e);return gpsError(e)});
    assert.equal(await page.locator('#start-selected').textContent(),errorText);
    // A pending map pick must not survive a successful import; use the actual input
    // handler directly to cover the case where a programmatic picker keeps the map open.
    await page.evaluate(()=>{streetPick='end';$('street-note').textContent='Sentetik eski harita seçimi'});
    await page.locator('#route-file').setInputFiles({name:'route.geojson',mimeType:'application/geo+json',buffer:Buffer.from(JSON.stringify(line(B)))});
    await page.waitForFunction(()=>routeLabel==='İçe aktarılan rota');await endpointCheck(page,B);
    assert.equal(await page.evaluate(()=>streetPick),'');assert.doesNotMatch(await page.locator('#street-note').textContent(),/Sentetik eski harita seçimi/);
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    assert.deepEqual(errors,[]);
    console.log(width,'route import and continuity regression PASS');
   }finally{await context.close()}
  }
  // No previous plan: disconnected file must not create a usable route or fuel plan.
  const context=await browser.newContext({viewport:{width:390,height:840},serviceWorkers:'block'});
  try{
   await fixture(context,[]);const {page,errors}=await openPage(context);
   await importFile(page,gap,'gap.geojson',false);
   assert.match(await page.locator('#route-file-note').textContent(),/kopuk veya yanlış sırada/);
   assert.equal(await page.evaluate(()=>routeLines),null);assert.equal(await page.evaluate(()=>journeyFuelRoute({})),'');
   assert.equal(await page.evaluate(()=>{try{routeGrid([[project(30,40),project(30.1,40)],[project(37.38,37.05),project(37.49,37.05)]],3);return false}catch{return true}}),true);
   await importFile(page,line([B[0],B[0]]),'zero.geojson',false);assert.match(await page.locator('#route-file-note').textContent(),/uzunluğu sıfır/);
   // Corrupt historic disconnected route cannot be restored; original local storage remains intact.
   const original=await page.evaluate(()=>{const p=collectTrip();p.lines=[[[...project(30,40)],[...project(30.1,40)]],[[...project(37.38,37.05)],[...project(37.49,37.05)]]];p.label='İçe aktarılan rota';const raw=JSON.stringify(p);localStorage.setItem(TRIPKEY,raw);return raw});
   await page.reload();await page.locator('#jump-explore').waitFor({state:'visible'});
   assert.equal(await page.evaluate(()=>routeLines),null);
   assert.equal(await page.evaluate(()=>tripStorageBlocked),true);
   assert.equal(await page.evaluate(()=>localStorage.getItem(TRIPKEY)),original);
   assert.deepEqual(errors,[]);
   console.log('Disconnected empty/imported saved backup fails closed PASS');
  }finally{await context.close()}
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
