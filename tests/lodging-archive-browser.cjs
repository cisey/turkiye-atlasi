const { chromium }=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const crypto=require('node:crypto');
const origin='https://cisey.github.io/turkiye-atlasi/';
const source='https://cisey.github.io/konaklama/lr-data.json';
const html=fs.readFileSync('yerel-atlas.html','utf8');
const config=JSON.parse(html.match(/config=(\{.*?\}), types=/s)?.[1]||html.match(/config=(\{.*?\});/s)?.[1]||'{}');
const names=config.provinces?.map(p=>p.name);
assert.equal(names?.length,81);
const rev=html.match(/sourceRevision:'([a-f0-9]{40})'/)[1];
const docs={}; let i=0;
for(const name of names) {
 const records=[{id:'private:'+String(i++).padStart(64,'0'),name:'Test Otel '+name,district:'Merkez',type:'otel',rating:4.7,reviews:800,official_stars:null,source_lat:40,source_lon:33,quality_status:'lexical_consistent_candidate'}];
 if(name==='Gaziantep') records.push({...records[0],id:'private:'+String(i++).padStart(64,'0'),name:'Test Pansiyon',district:'Nizip',type:'pansiyon',rating:3.5,reviews:20});
 docs['konaklama-'+String(Object.keys(docs).length+1).padStart(2,'0')+'.json']=JSON.stringify({format:'private-lr-lodging-v1',revision:rev,province:name,records});
}
const fixture=Buffer.from(JSON.stringify({format:'lr-lodging-public-v1',docs}));
const digest=crypto.createHash('sha256').update(fixture).digest('hex');
const testHtml=html.replace(/sha256:'[a-f0-9]{64}',sourceRevision:/,"sha256:'"+digest+"',sourceRevision:").replace(/bytes:\d+,count:\d+/,'bytes:'+fixture.length+',count:'+i);
assert.notEqual(testHtml,html);
(async()=>{
 const browser=await chromium.launch();
 try{
 for(const width of [320,360,390,430,1366])for(const theme of ['light','dark']){
  const ctx=await browser.newContext({viewport:{width,height:850},colorScheme:theme,serviceWorkers:'block'});
  await ctx.addInitScript(theme=>localStorage.setItem('tema',theme),theme);
  const page=await ctx.newPage(),errors=[];let fetches=0;
  page.on('pageerror',e=>errors.push(e.message));
  await ctx.route('**/*',async route=>{
   const url=new URL(route.request().url());
   if(url.href===source){fetches++;return route.fulfill({contentType:'application/json',body:fixture})}
   if(url.origin==='https://cisey.github.io'&&url.pathname.startsWith('/turkiye-atlasi/')){
    const file=url.pathname.slice('/turkiye-atlasi/'.length)||'index.html';
    if(file==='yerel-atlas.html')return route.fulfill({contentType:'text/html; charset=utf-8',body:testHtml});
    if(['index.html','vendor/leaflet.js','vendor/leaflet.css','manifest.webmanifest','atlas-icon-192.png','atlas-icon-512.png','atlas-icon.svg'].includes(file))return route.fulfill({path:file});
   }
   if(url.hostname==='raw.githubusercontent.com'&&url.pathname.includes('/yemek/')){
    const il=decodeURIComponent(url.pathname.split('/').pop().replace('.json',''));
    return route.fulfill({json:{schema_version:2,il,I:[{id:'yemek-1',n:'Test lokanta',c:'Şahinbey',t:'Lokanta',p:4.5,y:100,e:37.1,b:37.3}]},headers:{'access-control-allow-origin':'*'}});
   }
   if(url.hostname==='raw.githubusercontent.com'&&url.pathname.endsWith('/istasyonlar_yakit.json'))return route.fulfill({json:[
    {tur:'yakit',m:'SH',n:'25 ARALIK',il:'GAZİANTEP',ic:'ŞAHİNBEY',e:37.039089,b:37.379242,f:[]},
    {tur:'yakit',m:'PO',n:'Normal Test',il:'GAZİANTEP',ic:'ŞEHİTKAMİL',e:37.1,b:37.42,f:[]},
    {tur:'yakit',m:'SH',n:'Çelişkili Test',il:'GAZİANTEP',ic:'ŞEHİTKAMİL',e:37.061245,b:37.35935,f:[]}
   ],headers:{'access-control-allow-origin':'*'}});
   if(url.hostname==='raw.githubusercontent.com'&&url.pathname.endsWith('/istasyonlar_sarj.json'))return route.fulfill({json:[
    {tur:'sarj',m:'LUMİCLE',n:'27-ŞEHİTKAMİL-MÜCAHİTLER-DORU',il:'GAZİANTEP',ic:'ŞEHİTKAMİL',e:37.080601,b:37.364172,f:['dc'],kw:120},
    {tur:'sarj',m:'zes',n:'Normal Şarj Test',il:'GAZİANTEP',ic:'ŞEHİTKAMİL',e:37.15,b:37.42,f:['dc'],kw:120},
    {tur:'sarj',m:'WAT',n:'41 Burda AVM',il:'KOCAELİ',ic:'İZMİT',e:40.748607,b:29.947478,f:['sarj','dc'],kw:120},
    {tur:'sarj',m:'VOLTRUN',n:'41 BURDA AVM',il:'KOCAELİ',ic:'İZMİT',e:40.765441,b:29.940809,f:['sarj']},
    {tur:'sarj',m:'zes',n:'Emex Otel',il:'KOCAELİ',ic:'İZMİT',e:40.765441,b:29.940809,f:['sarj']},
    {tur:'sarj',m:'e-POwer',n:'Petrol Ofisi - Kocaeli Üniversitesi',il:'KOCAELİ',ic:'İZMİT',e:40.765441,b:29.940809,f:['sarj','dc'],kw:75},
    {tur:'sarj',m:'MEHMETÇİK ENERJİ GRUBU',n:'ÇILEK AKARYAKIT İZMİT SANAYİ',il:'KOCAELİ',ic:'İZMİT',e:40.765441,b:29.940809,f:['sarj']}
   ],headers:{'access-control-allow-origin':'*'}});
   if(url.hostname==='raw.githubusercontent.com')return route.fulfill({json:[],headers:{'access-control-allow-origin':'*'}});
   return route.abort();
  });
  await page.goto(origin+'yerel-atlas.html');
  await page.waitForFunction(()=>active==='lezzet'&&!request);
  const selectorTheme=await page.evaluate(()=>{const p=getComputedStyle(document.querySelector('#province')),q=getComputedStyle(document.querySelector('#query'));return {theme:document.documentElement.dataset.tema,bg:p.backgroundColor,border:p.borderTopColor,text:p.color,queryBg:q.backgroundColor,queryBorder:q.borderTopColor,queryText:q.color}});assert.equal(selectorTheme.theme,theme);assert.equal(selectorTheme.bg,selectorTheme.queryBg,JSON.stringify(selectorTheme));assert.equal(selectorTheme.border,selectorTheme.queryBorder,JSON.stringify(selectorTheme));assert.equal(selectorTheme.text,selectorTheme.queryText,JSON.stringify(selectorTheme));console.log('PASS neutral city selector',width,theme,selectorTheme.bg,selectorTheme.border,selectorTheme.text);
  await page.locator('#explore-kind-tabs [data-kind=konaklama]').click();
  await page.waitForFunction(()=>active==='konaklama'&&!request&&rows.length===2);
  assert.equal(fetches,1);
  assert.equal(await page.locator('.record-card[data-kind=konaklama]').count(),2);
  assert.equal(await page.locator('.record-card .rating-value').first().innerText(),'4,7 ★');
  assert.match(await page.locator('.record-card .record-badge small').first().innerText(),/800/);
  assert.match(await page.locator('.record-card .record-map').first().getAttribute('href'),/google\.com\/maps\/search/);
  assert.equal(await page.evaluate(()=>rows.every(r=>r.lat===null&&r.lon===null&&!routePointEligible(r))),true);
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  if(width<1024){const chips=await page.locator('#explore-kind-tabs').evaluate(e=>({clientWidth:e.clientWidth,scrollWidth:e.scrollWidth,items:[...e.querySelectorAll('button')].map(b=>({top:b.getBoundingClientRect().top,width:b.getBoundingClientRect().width,height:b.getBoundingClientRect().height,clientWidth:b.clientWidth,scrollWidth:b.scrollWidth}))}));assert.equal(chips.items.length,6);assert.ok(chips.items.every(b=>Math.abs(b.top-chips.items[0].top)<1&&b.width>=43.9&&b.height>=43.9&&b.scrollWidth<=b.clientWidth+1),JSON.stringify(chips));assert.ok(chips.scrollWidth<=chips.clientWidth+1,JSON.stringify(chips));console.log('PASS all six mobile categories in one row',width,theme);}
  if(!(await page.locator('#filter-drawer').isVisible()))await page.locator('#filter-toggle').click();
  await page.locator('#min-rating').fill('4.0');
  await page.waitForFunction(()=>document.querySelectorAll('.record-card').length===1);
  await page.locator('#min-rating').fill('');
  await page.locator('#min-reviews').fill('100');
  await page.waitForFunction(()=>document.querySelectorAll('.record-card').length===1);
  await page.locator('#min-reviews').fill('');
  await page.waitForFunction(()=>document.querySelectorAll('.record-card').length===2);
  await page.locator('#district').selectOption('Nizip');
  await page.waitForFunction(()=>document.querySelectorAll('.record-card').length===1);
  assert.match(await page.locator('.record-card').innerText(),/Test Pansiyon/);
  await page.locator('#district').selectOption('');
  if(width<1024)await page.locator('#filter-close').click();
  await page.locator('.record-card .record-fav').first().click();
  await page.waitForFunction(()=>bookmarks.some(r=>r[0]==='konaklama'));
  await page.locator('#province').selectOption('Kocaeli');
  await page.waitForFunction(()=>active==='konaklama'&&!request&&rows.length===1);
  assert.equal(fetches,1,'reuse verified session package');
  await page.locator('#province').selectOption('Gaziantep');
  await page.waitForFunction(()=>active==='konaklama'&&!request&&rows.length===2);
  await page.locator('#explore-kind-tabs [data-kind=fuel]').click();
  await page.waitForFunction(()=>active==='fuel'&&!request&&rows.length===3);
  const fuel=page.locator('.record-card[data-kind=fuel]');
  const shell=fuel.filter({hasText:'25 ARALIK'}),normal=fuel.filter({hasText:'Normal Test'}),bad=fuel.filter({hasText:'Çelişkili Test'});
  assert.match(await shell.locator('.record-map').getAttribute('href'),/destination_place_id=ChIJrVirwprhMRUReAKt_Jit47o/);
  assert.equal(await normal.locator('.record-map').textContent(),'Yol Tarifi ↗');
  assert.match(await normal.locator('.record-map').getAttribute('href'),/destination=37.1%2C37.42/);
  assert.equal(await bad.locator('.record-map').count(),0);assert.match(await bad.innerText(),/Konum incelemede/);
  assert.equal(await page.evaluate(()=>rows.filter(r=>r.stationReview).every(r=>!routePointEligible(r)&&r.lat===null&&r.lon===null)),true);
  await page.locator('#explore-kind-tabs [data-kind=charge]').click();
  await page.waitForFunction(()=>active==='charge'&&!request&&rows.length===2);
  const charge=page.locator('.record-card[data-kind=charge]');
  assert.equal(await charge.filter({hasText:'Normal Şarj Test'}).locator('.record-map').textContent(),'Yol Tarifi ↗');
  assert.equal(await charge.filter({hasText:'MÜCAHİTLER-DORU'}).locator('.record-map').count(),0);
  await page.locator('#province').selectOption('Kocaeli');
  await page.waitForFunction(()=>active==='charge'&&!request&&rows.length===5);
  for(const card of await page.locator('.record-card[data-kind=charge]').all()){
   const text=await card.innerText(),held=/41 burda avm/i.test(text);
   assert.equal(await card.locator('.record-map').count(),held?0:1,text);
   if(held)assert.match(text,/Konum incelemede/);
  }
  assert.equal(await page.evaluate(()=>rows.filter(r=>r.stationReview).length),2);
  assert.equal(await page.evaluate(()=>rows.filter(r=>r.stationReview).every(r=>!routePointEligible(r)&&r.lat===null&&r.lon===null&&r.mapTarget===null)),true);
  assert.equal(await page.evaluate(()=>rows.filter(r=>!r.stationReview&&r.lat===40.765441&&r.lon===29.940809).length),3);
  console.log('PASS station links and review guard',width,theme);
  await page.locator('#jump-route').click();
  assert.equal(await page.evaluate(()=>enabledKinds(true).includes('konaklama')),false);
  assert.equal(await page.locator('#journey-kind-tabs [data-kind=konaklama]').count(),0);
  assert.deepEqual(errors,[]);
  console.log('PASS lodging archive',width,theme);
  await ctx.close();
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
