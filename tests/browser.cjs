const { chromium, webkit } = require('playwright');
const assert = require('node:assert/strict');
(async () => {
 for (const engine of [chromium, webkit]) {
  const browser = await engine.launch();
  try {
   for (const width of [360,390,430,768,1440]) {
    const page = await browser.newPage({viewport:{width,height:800},colorScheme:'light'});
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    for (const name of ['index','kesfet','yolculuk','favoriler']) {
     const response = await page.goto('http://127.0.0.1:8000/turkiye-atlasi/'+name+'.html');
     assert.equal(response.status(),200);
     assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),name+' overflow '+width);
     assert.equal(await page.locator('nav a[aria-current=page]').getAttribute('href'),'./'+name+'.html');
     await page.locator('#tema').click();
     const theme = await page.locator('html').getAttribute('data-theme');
     assert.ok(['dark','light'].includes(theme));
     await page.reload();
     assert.equal(await page.locator('html').getAttribute('data-theme'),theme);
     assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    }
    await page.locator('nav a[href="./index.html"]').click();
    assert.ok(page.url().endsWith('/index.html'));
    assert.deepEqual(errors,[]);
    await page.close();
    console.log(engine.name(),width,'PASS');
   }
  } finally { await browser.close(); }
 }
})().catch(e=>{console.error(e);process.exitCode=1});
