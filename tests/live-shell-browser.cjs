const { chromium, webkit }=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const origin='https://cisey.github.io/turkiye-atlasi/';
(async()=>{
 for(const engine of [chromium,webkit]){
  const browser=await engine.launch();
  try{
   for(const width of [360,390,430,1280]){
    const context=await browser.newContext({viewport:{width,height:800},serviceWorkers:'block'});
    const page=await context.newPage(),errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    await context.route('**/*',async route=>{
      const url=new URL(route.request().url());
      if(url.origin==='https://cisey.github.io'&&url.pathname.startsWith('/turkiye-atlasi/')){
        const file=url.pathname.slice('/turkiye-atlasi/'.length)||'index.html';
        if(['index.html','yerel-atlas.html','manifest.webmanifest','atlas-icon.svg'].includes(file)){
          return route.fulfill({path:file,contentType:file.endsWith('.html')?'text/html; charset=utf-8':file.endsWith('.svg')?'image/svg+xml':'application/manifest+json'});
        }
      }
      if(['vendor/leaflet.js','vendor/leaflet.css'].includes(url.pathname.replace('/turkiye-atlasi/','')))return route.fulfill({path:url.pathname.replace('/turkiye-atlasi/',''),contentType:url.pathname.endsWith('.js')?'application/javascript':'text/css'});
      if(url.hostname==='raw.githubusercontent.com'&&url.pathname.includes('/lezzet-atlasi/')&&/\/data\/iller\/[^/]+\.json$/.test(url.pathname)){const il=decodeURIComponent(url.pathname.split('/').pop().replace('.json',''));return route.fulfill({json:{schema_version:2,il,I:Array.from({length:8},(_,i)=>({id:'test-'+i,n:'Örnek kebap '+i,c:'Merkez',t:'Kebapçı',S:'Döner & Kebap',p:4.8,y:8000+i,e:37.05+i*.002,b:37.38+i*.002,...(i===0?{}:{l:'https://www.google.com/maps?cid=12345'})}))},headers:{'access-control-allow-origin':'*'}})}
      if(url.hostname==='raw.githubusercontent.com'&&url.pathname.includes('/gezi-atlasi/'))return route.fulfill({json:[{id:'gezi-test',city:'Gaziantep',district:'Şahinbey',name:'Örnek müze',tur:'Müze',lat:37.1,lon:37.4,google_puan:4.8,google_oy:400,google_cid:'12345'}],headers:{'access-control-allow-origin':'*'}});
      return route.abort();
    });
    await page.goto(origin);
    await page.waitForURL('**/yerel-atlas.html');
    await page.locator('#jump-explore').waitFor({state:'visible'});

    const expected=width>=1024?'desktop':'mobile';
    assert.equal(await page.locator('html').getAttribute('data-layout'),expected);
    assert.equal(await page.locator('#layout-'+expected).getAttribute('aria-pressed'),'true');
    if(width===1280){
     await page.locator('.record-card').first().waitFor();
     assert.ok(await page.locator('main').evaluate(e=>e.getBoundingClientRect().width>850),'desktop must use available width');
     assert.ok(await page.locator('#cards').evaluate(e=>getComputedStyle(e).gridTemplateColumns.split(' ').length>=2),'desktop cards must use multiple columns');
     assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'desktop overflow');
     await page.locator('#explore-map').click();await page.waitForFunction(()=>streetReady);
     assert.ok(await page.evaluate(()=>$('street-panel').getBoundingClientRect().left>$('cards').getBoundingClientRect().left),'desktop map beside records');
     await page.locator('#layout-mobile').click();
     assert.equal(await page.locator('html').getAttribute('data-layout'),'mobile');
     assert.ok(await page.locator('main').evaluate(e=>e.getBoundingClientRect().width<=850));
     assert.equal(await page.locator('#street-panel').isVisible(),true,'switch must not close map');
     await page.reload();
     assert.equal(await page.locator('html').getAttribute('data-layout'),'mobile');
     await page.locator('#layout-desktop').click();
     assert.equal(await page.locator('html').getAttribute('data-layout'),'desktop');
     await page.setViewportSize({width:390,height:800});
     assert.equal(await page.locator('html').getAttribute('data-layout'),'desktop');
     assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'forced desktop narrow overflow');
     await page.reload();
     assert.equal(await page.locator('html').getAttribute('data-layout'),'desktop');
     await page.locator('.record-card').first().waitFor();
     const cardHeight=()=>page.locator('.record-card').first().evaluate(e=>e.getBoundingClientRect().height);
     const desktopNarrow=await cardHeight();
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
    await page.reload();
    await page.locator('#jump-explore').waitFor({state:'visible'});
    assert.equal(await page.locator('html').getAttribute('data-tema'),theme);
    if(engine===chromium&&width===390){
     await page.locator('.record-card').first().waitFor();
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
     assert.ok(await page.locator('.record-fav').first().evaluate(e=>e.getBoundingClientRect().height>=36),'favorite touch target too small');
     assert.equal(await page.locator('.record-map.coordinate-only').textContent(),'Yaklaşık ↗');
     assert.ok(await page.locator('.record-map:not(.coordinate-only)').first().getAttribute('href')==='https://www.google.com/maps?cid=12345');
     await page.locator('#filter-toggle').click();await page.locator('#min-rating').selectOption('4.9');
     assert.equal(await page.locator('.record-card').count(),0);
     await page.locator('#active-filters button').filter({hasText:'4,9+'}).click();
     await page.locator('.record-card').first().waitFor();
     await page.locator('#filter-toggle').click();
     await page.locator('#province').selectOption('Sakarya');await page.waitForFunction(()=>active==='lezzet'&&rows[0]?.p==='Sakarya');
     await page.locator('#province').selectOption('Gaziantep');await page.waitForFunction(()=>active==='lezzet'&&rows[0]?.p==='Gaziantep');
     await page.locator('#explore-kind-tabs button[data-kind=gezi]').click();await page.waitForFunction(()=>active==='gezi');
     await page.locator('#explore-kind-tabs button[data-kind=lezzet]').click();await page.waitForFunction(()=>active==='lezzet');
     await page.evaluate(()=>{routeLines=[[project(30,40),project(30.1,40.1)]];mapOpen=true;show()});
     assert.equal(await page.locator('#plot polyline').count(),0,'old route must not be drawn in explore');
     await page.evaluate(()=>{routeLines=null;mapOpen=false;show()});
     await page.locator('#explore-map').click();await page.waitForFunction(()=>streetReady);
     assert.equal(await page.locator('#street-frame iframe').count(),0);
     assert.equal(await page.locator('#map.leaflet-container').count(),1);
     await page.locator('#explore-map').click();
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
    await page.evaluate(()=>{
      routeLines=[[project(30,40),project(30.1,40.1)]]; rows=[{k:'gezi',p:'Sakarya',d:'Geyve',cat:'Müze',name:'Test durağı',lat:40.05,lon:30.05,rating:4.5,reviews:100,visitMin:30}];active='gezi';
      tripStops=[{key:'fixture',kind:'gezi',name:'Test durağı',lat:40.05,lon:30.05,along:5,plannedMin:30}];
      updateRoute();show();
    });
    assert.equal(await page.locator('#trip-stops-title').textContent(),'Duraklarım (1)');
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
     assert.deepEqual(await disk(),['fav-A','fav-B']);
     await second.waitForFunction(()=>bookmarks.length===2);
     await page.waitForFunction(()=>bookmarks.length===2);
     assert.equal(await page.locator('#jump-favorites').textContent(),'Favoriler (2)');
     assert.deepEqual(await Promise.all([page.evaluate(ref=>toggleFavorite({ref},true),a),add(second,d)]),[true,true]);
     assert.deepEqual(await disk(),['fav-B','fav-D']);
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
