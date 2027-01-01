const {chromium}=require('playwright');
const assert=require('node:assert/strict'),fs=require('node:fs');
const origin='https://cisey.github.io/turkiye-atlasi/',A=[[37.38,37.05],[37.49,37.05]],far=[[30,40],[30.1,40]];
const line=coordinates=>({type:'LineString',coordinates});
const food=(n='Deneme 1',lon=37.4)=>({schema_version:2,il:'Gaziantep',I:[{id:'same-id',n,c:'Merkez',t:'Kebapçı',S:'Döner & Kebap',p:4.8,y:100,e:37.05,b:lon}]});
async function setup(context,external,failRoute){
 await context.route(/./,async r=>{
  const u=new URL(r.request().url());
  if(u.origin==='https://cisey.github.io'&&u.pathname.startsWith('/turkiye-atlasi/')){
   const file=u.pathname.slice('/turkiye-atlasi/'.length)||'index.html';
   if(['index.html','yerel-atlas.html','manifest.webmanifest','atlas-icon.svg','atlas-icon-192.png','atlas-icon-512.png','vendor/leaflet.js','vendor/leaflet.css','css/ortak.css'].includes(file))
    return r.fulfill({path:file,contentType:file.endsWith('.html')?'text/html; charset=utf-8':file.endsWith('.js')?'application/javascript':file.endsWith('.css')?'text/css':file.endsWith('.svg')?'image/svg+xml':file.endsWith('.png')?'image/png':'application/manifest+json'});
  }
  external.push(u.hostname);
  const headers={'access-control-allow-origin':'*'};
  if(u.hostname==='raw.githubusercontent.com'){
   if(u.pathname.includes('/yemek/')&&u.pathname.endsWith('/Gaziantep.json'))return r.fulfill({json:food(),headers});
   if(u.pathname.includes('/gezi/'))return r.fulfill({json:[{id:'museum',city:'Gaziantep',name:'Deneme Müze',district:'Merkez',tur:'Müze',lat:37.05,lon:37.40}],headers});
   if(u.pathname.endsWith('istasyonlar_yakit.json'))return r.fulfill({json:[{tur:'yakit',il:'Gaziantep',ic:'Merkez',n:'Deneme Yakıt',m:'OP',e:37.05,b:37.4,f:[]}],headers});
   if(u.pathname.endsWith('istasyonlar_sarj.json'))return r.fulfill({json:[{tur:'sarj',il:'Gaziantep',ic:'Merkez',n:'Deneme Şarj',m:'AC',e:37.05,b:37.4,f:['ac']}],headers});
  }
  if(u.hostname==='router.project-osrm.org'){
   const pts=decodeURIComponent(u.pathname.split('/').at(-1)).split(';').map(p=>p.split(',').map(Number));
   return r.fulfill({json:{code:'Ok',waypoints:pts.map(location=>({location,distance:0})),routes:[{distance:10000,duration:600,geometry:line(failRoute()?far:pts),legs:[]}]},headers});
  }
  return r.abort();
 });
}
async function open(context,errors){
 const p=await context.newPage();p.on('pageerror',e=>errors.push(e.message));
 await p.goto(origin);await p.waitForURL(url=>url.pathname.endsWith('/yerel-atlas.html'));await p.locator('#jump-explore').waitFor();
 return p;
}
function localFile(doc){return {name:'Gaziantep.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(doc))}}
async function fileLoad(p,doc){
 await p.locator('#files').setInputFiles(localFile(doc));
 await p.waitForFunction(()=>!!rows.length&&active==='lezzet'&&!pinnedLoad&&!request);
}
(async()=>{
 const browser=await chromium.launch(process.env.ATLAS_CHROMIUM_EXE?{executablePath:process.env.ATLAS_CHROMIUM_EXE}:{});
 const external=[],errors=[];let routeBad=false;
 const ctx=await browser.newContext({viewport:{width:390,height:840},serviceWorkers:'block'});await setup(ctx,external,()=>routeBad);
 try{
  const p=await open(ctx,errors);
  await p.waitForFunction(()=>active==='lezzet'&&rows.length===1&&!request);
  assert.deepEqual(external,['raw.githubusercontent.com'],'first root launch loads only selected food data');
  assert.equal(await p.locator('#load').isVisible(),false);
  console.log('G10 automatic selected default load PASS');
  const typed=await p.evaluate(()=>{
   const r={il:'Gaziantep',ic:'Merkez',n:'Sentetik',m:'OP',e:37.05,b:37.4,f:[]};
   const doc=[{...r,tur:'sarj'},r,{...r,tur:'yakit'}],a=adapt([doc],'fuel','Gaziantep');
   return {n:a.result.length,wrong:a.wrongType,id:a.result[0].ref[3],migration:migrationRows([doc],'fuel','Gaziantep').map(x=>x.id)}
  });
  assert.deepEqual(typed,{n:1,wrong:2,id:'row:2',migration:['row:2']});console.log('G03 type guard PASS');
  await p.evaluate(A=>{setJourneyMode(true,false);setNamedEndpoint('start',A[0].slice().reverse(),'A');setNamedEndpoint('end',A[1].slice().reverse(),'B');routeLines=readRoute(JSON.stringify({type:'LineString',coordinates:A}),false);routeLabel='Sentetik';type.value='lezzet';province.value='Gaziantep';updateRoute();show()},A);
  await fileLoad(p,food());await p.locator('.trip-add').first().click();
  const legacy=await p.evaluate(()=>({key:tripStops[0].key,lat:tripStops[0].lat,lon:tripStops[0].lon,ref:rows[0].ref}));
  assert.match(legacy.key,/local-file.*[a-f0-9]{64}/);assert.equal(legacy.ref,null);
  await fileLoad(p,food('Deneme 2',37.41));assert.equal(await p.locator('.trip-add').first().getAttribute('aria-pressed'),'false');
  await p.locator('.trip-add').first().click();assert.equal(await p.evaluate(()=>tripStops.length),2);
  assert.equal(await p.evaluate(()=>tripStops[0].key),legacy.key);
  await fileLoad(p,food());assert.equal(await p.locator('.trip-add').first().getAttribute('aria-pressed'),'true');
  await p.locator('.trip-add').first().click();assert.equal(await p.evaluate(()=>tripStops.length),1);
  assert.equal(await p.evaluate(()=>tripStops[0].name),'Deneme 2');console.log('G04 local file digest PASS');
  await p.evaluate(()=>{const b=collectTrip();b.stops=[{key:'far',kind:'fuel',name:'Uzak',lat:34.5,lon:24.5,along:1,near:0}];b.applied='["far"]';b.drive=100;b.routeActive=true;restoreTrip(b)});
  assert.deepEqual(await p.evaluate(()=>({along:tripStops[0].along,near:tripStops[0].near,applied:tripApplied,drive:tripDriveMin})),{along:null,near:null,applied:null,drive:null});
  assert.match(await p.locator('#trip-stop-note').textContent(),/rota yakınlığı dışında/);
  await p.evaluate(()=>{openJourneyExport('ai-stops');$('journey-ai-question').value='fuel';formatJourneyExport()});
  const exportText=await p.locator('#journey-export-text').inputValue();
  assert.match(exportText,/istasyon yakıt hesabına alınmadı/);assert.doesNotMatch(exportText,/Akaryakıt · Uzak/);
  await p.locator('#journey-export-dialog').evaluate(d=>d.close());console.log('G05 restored offsets PASS');
  routeBad=true;const before=await p.evaluate(()=>JSON.stringify(routeLines));
  await p.evaluate(()=>lastRouteRequest=0);await p.locator('#route-build').click();
  await p.waitForFunction(()=>!routeRequest);
  assert.equal(await p.evaluate(()=>JSON.stringify(routeLines)),before);assert.match(await p.locator('#route-status').textContent(),/uyuşmuyor/);
  const wrongOrder=await p.evaluate(()=>{const pts=[[37.38,37.05],[37.46,37.05],[37.40,37.05],[37.49,37.05]];try{verifiedOSRMLines({geometry:{type:'LineString',coordinates:[pts[0],pts[2],pts[1],pts[3]]}},pts,pts);return false}catch{return true}});
  assert.equal(wrongOrder,true);console.log('G06 wrong route geometry/order PASS');
  routeBad=false;
  await p.evaluate(async()=>{resetCitySuggestions();await suggestCities()});
  assert.ok(await p.locator('#route-manual-cities').isVisible());assert.equal(await p.locator('#route-cities').isDisabled(),false);
  await p.locator('#route-manual-select').selectOption('Gaziantep');await p.locator('#route-manual-add').click();await p.locator('#route-manual-apply').click();
  await p.waitForFunction(()=>active==='all'&&!request&&rows.some(r=>r.k==='fuel'));
  assert.equal(await p.evaluate(()=>routeCitySource),'manual');assert.equal(await p.evaluate(()=>effectiveDistrictScope()),'distance-only');
  await p.evaluate(()=>{openJourneyExport('ai');$('journey-ai-question').value='fuel';formatJourneyExport()});
  const text=await p.locator('#journey-export-text').inputValue();
  assert.match(text,/yalnız mesafe filtresi/);assert.match(text,/Elle seçilen iller: Gaziantep/);assert.doesNotMatch(text,/Yalnız geçilen ilçeler/);
  await p.locator('#journey-export-dialog').evaluate(d=>d.close());console.log('G07/G08 truthful scope and manual province PASS');
  const saved=await p.evaluate(async()=>{await mutateTripList(()=>[{name:'Kapalı kayıt',plan:collectTrip()}]);storeTrip();return localStorage.getItem(TRIPLIST)});
  const activeRaw=await p.evaluate(()=>localStorage.getItem(TRIPKEY));
  const restoreExternal=[],restore=await browser.newContext({viewport:{width:1366,height:840},serviceWorkers:'block'});
  await setup(restore,restoreExternal,()=>false);await restore.addInitScript(raw=>localStorage.setItem('atlas-trip-v1',raw),activeRaw);
  try{const restored=await open(restore,errors);await restored.waitForFunction(()=>active==='lezzet'&&!request);assert.deepEqual(restoreExternal,['raw.githubusercontent.com']);assert.equal(await restored.evaluate(()=>!!routeLines),true)}
  finally{await restore.close()}
  await p.locator('#route-clear').click();
  const cleared=await p.evaluate(()=>JSON.parse(localStorage.getItem(TRIPKEY)));
  assert.deepEqual([cleared.start,cleared.end,cleared.startName,cleared.endName,cleared.lines,cleared.importedEndpoints,cleared.stops],['','','','',null,null,[]]);
  assert.equal(await p.evaluate(()=>localStorage.getItem(TRIPLIST)),saved);
  external.length=0;await p.reload();await p.waitForFunction(()=>active==='lezzet'&&!request);assert.deepEqual(external,['raw.githubusercontent.com']);console.log('G09 active coordinate erase and G10 reload PASS');
  const refs=Array.from({length:500},(_,i)=>['gezi','Gaziantep','a'.repeat(40),'ş'.repeat(150)+i]);
  const backup={format:'atlas-local-bookmarks-v1',refs},bytes=Buffer.from(JSON.stringify(backup,null,2));
  assert.ok(bytes.length>150000);
  await p.locator('#import-favs').setInputFiles({name:'old-favs.json',mimeType:'application/json',buffer:bytes});
  await p.waitForFunction(()=>bookmarks.length===500);
  const download=p.waitForEvent('download');await p.evaluate(()=>exportFavorites());
  const exported=fs.readFileSync(await (await download).path());assert.ok(exported.length>150000);
  const other=await browser.newContext({viewport:{width:390,height:840},serviceWorkers:'block'});await setup(other,[],()=>false);
  try{const q=await open(other,errors);await q.locator('#import-favs').setInputFiles({name:'export.json',mimeType:'application/json',buffer:exported});await q.waitForFunction(()=>bookmarks.length===500);assert.deepEqual(await q.evaluate(()=>bookmarks),refs)}finally{await other.close()}
  console.log('G12 UTF-8 old and export file roundtrip PASS');
  await p.setViewportSize({width:1366,height:840});await p.waitForFunction(()=>document.documentElement.dataset.layout==='desktop');
  await p.waitForFunction(()=>active==='lezzet');
  await p.locator('#explore-map').click();await p.waitForFunction(()=>streetReady);
  await p.locator('#explore-kind-tabs button[data-kind=gezi]').click();await p.waitForFunction(()=>active==='gezi');
  await p.locator('#jump-favorites').click();await p.waitForTimeout(300);assert.deepEqual(errors,[]);
  console.log('G13 Leaflet transition PASS');
  const bounded=await p.evaluate(async()=>{
   let made=0,canceled=false,failed=false;
   const stream=new ReadableStream({pull(controller){made++;controller.enqueue(new Uint8Array(40));if(made===20)controller.close()},cancel(){canceled=true}},{highWaterMark:0});
   try{await boundedResponseBytes(new Response(stream),100,'Sentetik')}catch(e){failed=e.message.includes('fazla büyük')}
   const ok=await boundedJSON(new Response('["ş"]'),100,'Sentetik');
   return {made,canceled,failed,ok};
  });
  assert.deepEqual(bounded,{made:3,canceled:true,failed:true,ok:['ş']});console.log('G15 bounded streaming PASS');
  assert.deepEqual(errors,[]);
 }finally{await ctx.close();await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
