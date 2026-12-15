const { chromium, webkit }=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const origin='https://cisey.github.io/turkiye-atlasi/';
(async()=>{
 for(const engine of [chromium,webkit]){
  const browser=await engine.launch();
  try{
   for(const width of [360,430]){
    const context=await browser.newContext({viewport:{width,height:800},serviceWorkers:'block'});
    const page=await context.newPage(),errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    await page.route('**/*',async route=>{
      const url=new URL(route.request().url());
      if(url.origin==='https://cisey.github.io'&&url.pathname.startsWith('/turkiye-atlasi/')){
        const file=url.pathname.slice('/turkiye-atlasi/'.length)||'index.html';
        if(['index.html','yerel-atlas.html','manifest.webmanifest','atlas-icon.svg'].includes(file)){
          return route.fulfill({path:file,contentType:file.endsWith('.html')?'text/html; charset=utf-8':file.endsWith('.svg')?'image/svg+xml':'application/manifest+json'});
        }
      }
      return route.abort();
    });
    await page.goto(origin);
    await page.waitForURL('**/yerel-atlas.html');
    await page.locator('#jump-explore').waitFor({state:'visible'});
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'mobile overflow');
    await page.locator('#theme-toggle').click();
    const theme=await page.locator('html').getAttribute('data-tema');
    await page.reload();
    await page.locator('#jump-explore').waitFor({state:'visible'});
    assert.equal(await page.locator('html').getAttribute('data-tema'),theme);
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
    assert.deepEqual(errors,[]);
    await context.close();
    console.log(engine.name(),width,'live shell fixture PASS');
   }
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
