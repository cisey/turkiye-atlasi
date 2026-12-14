const { chromium, webkit } = require('playwright');
const assert = require('node:assert/strict');
(async () => {
 for (const engine of [chromium, webkit]) {
  const browser = await engine.launch();
  try {
   for (const width of [360,390,430,768,1440]) for (const colorScheme of ['light','dark']) {
    const page = await browser.newPage({viewport:{width,height:800},colorScheme});
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    page.on('requestfailed', req => errors.push(req.url()+' '+req.failure()?.errorText));
    page.on('response', res => { if (res.status()>=400) errors.push(res.url()+' '+res.status()); });
    // The discovery page starts an async data fetch. Wait for its verified
    // card before reloading/navigating so intentional navigation does not
    // abort an in-flight request and produce a false network failure.
    const ready=async name=>{
     if(name==='kesfet')await page.locator('.explore-card').first().waitFor();
    };
    let expectedTheme = colorScheme;
    for (const name of ['index','kesfet','yolculuk','favoriler']) {
     const response = await page.goto('http://127.0.0.1:8000/turkiye-atlasi/'+name+'.html');
     assert.equal(response.status(),200);
     await ready(name);
     assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),name+' overflow '+width);
     assert.equal(await page.locator('nav a[aria-current=page]').getAttribute('href'),'./'+name+'.html');
     const before = await page.evaluate(()=>document.documentElement.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'));
     assert.equal(before,expectedTheme);
     for (const el of await page.locator('#tema, nav a').all()) {
      const rect = await el.boundingBox();
      assert.ok(rect && rect.width >= 44 && rect.height >= 44, 'touch target '+name+' '+width);
     }
     await page.locator('#tema').click();
     const theme = await page.locator('html').getAttribute('data-theme');
     assert.equal(theme,before==='dark'?'light':'dark');
     expectedTheme = theme;
     await page.reload();
     await ready(name);
     assert.equal(await page.locator('html').getAttribute('data-theme'),theme);
     assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    }
    for (const target of ['index','kesfet','yolculuk','favoriler','index']) {
     await page.locator('nav a[href="./'+target+'.html"]').click();
     await page.waitForURL('**/'+target+'.html');
     await ready(target);
     assert.ok(page.url().endsWith('/'+target+'.html'));
    }
    assert.deepEqual(errors,[]);
    await page.close();
    console.log(engine.name(),width,colorScheme,'PASS');
   }
  } finally { await browser.close(); }
 }
})().catch(e=>{console.error(e);process.exitCode=1});
