const assert=require('node:assert/strict');
const {chromium,webkit}=require('playwright');
const base='http://127.0.0.1:8000/turkiye-atlasi/';
(async()=>{
 for(const engine of [chromium,webkit]){
  const browser=await engine.launch();
  try{
   for(const demo of ['basic','spatial']){
    const ctx=await browser.newContext({viewport:{width:390,height:800}});
    try{
     const page=await ctx.newPage(),errors=[];
     page.on('pageerror',e=>errors.push(e.message));
     await page.goto(base+'paging-'+demo+'/scale-demo.html');
     await page.locator('#state[data-status=ready]').waitFor();
     let count=0,steps=0;
     const ids=new Set();
     for(;;){
      const rows=await page.locator('#cards article').evaluateAll(nodes=>nodes.map(n=>n.dataset.id));
      assert.ok(rows.length>0&&rows.length<=50);
      const summary=await page.locator('#summary').textContent();
      assert.ok(summary.startsWith((count+1)+'–'+(count+rows.length)+' / 500 kayıt'),summary);
      for(const id of rows){assert.ok(!ids.has(id));ids.add(id)}
      count+=rows.length;
      if(await page.locator('#next').isDisabled())break;
      assert.ok(++steps<20);
      await page.locator('#next').click();
      await page.locator('#state[data-status=ready]').waitFor();
     }
     assert.equal(count,500);assert.equal(ids.size,500);
     await page.locator('#prev').click();await page.locator('#state[data-status=ready]').waitFor();
     const before=await page.locator('#summary').textContent();
     assert.ok(!before.startsWith('501–'),before);
     assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
     await page.goto(base+'empty-'+demo+'/scale-demo.html');
     await page.locator('#state[data-status=empty]').waitFor();
     assert.equal(await page.locator('#cards article').count(),0);
     assert.equal(await page.locator('#prev').isDisabled(),true);
     assert.equal(await page.locator('#next').isDisabled(),true);
     assert.match(await page.locator('#state').textContent(),/örnek kayıt yok/);
     assert.deepEqual(errors,[]);
     console.log('SCALE BYTE PAGING PASS '+engine.name()+' '+demo+' records='+count);
    }finally{await ctx.close()}
   }
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
