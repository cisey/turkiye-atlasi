const {chromium}=require('playwright');
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process');
const before=cp.execFileSync('git',['show','617d24db9163536d0efedbb4cebb0b6972e278d0:yerel-atlas.html'],{encoding:'utf8'}),after=fs.readFileSync('yerel-atlas.html','utf8');
(async()=>{const browser=await chromium.launch();fs.mkdirSync('mobile-review',{recursive:true});
try{for(const [version,html] of [['before',before],['after',after]])for(const width of [360,390,430])for(const theme of ['light','dark']){
const ctx=await browser.newContext({viewport:{width,height:844},serviceWorkers:'block'}),page=await ctx.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));await ctx.route('**/*',r=>r.request().url().endsWith('/yerel-atlas.html')?r.fulfill({body:html,contentType:'text/html; charset=utf-8'}):r.abort());
await page.goto('https://cisey.github.io/turkiye-atlasi/yerel-atlas.html');
await page.evaluate(theme=>{setTheme(theme);type.value='fuel';province.value='Sakarya';rows=[{k:'fuel',p:'Sakarya',d:'Geyve',cat:'Opet',name:'Örnek Akaryakıt İstasyonu',lat:40.05,lon:30.05},{k:'fuel',p:'Sakarya',d:'Geyve',cat:'Shell',name:'Örnek İstasyon',lat:40.06,lon:30.06}];active='fuel';syncSortOptions('fuel');show()},theme);
if(version==='after')assert.deepEqual(await page.locator('#quality-sort option').evaluateAll(x=>x.map(o=>o.value)),['nearest','az']);
for(const mode of ['explore','journey']){
if(mode==='journey')await page.evaluate(()=>{setJourneyMode(true);routeLines=[[project(30,40),project(30.1,40.1)]];routeLabel='Örnek rota';rows=[{k:'lezzet',p:'Sakarya',d:'Geyve',cat:'Dönerci',scoreGroup:'Döner & Kebap',name:'Örnek dönerci',lat:40.05,lon:30.05,rating:4.6,reviews:200}];active='all';updateRoute();show()});
await page.evaluate(()=>window.scrollTo(0,0));assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),version+' '+width+' '+theme+' '+mode+' overflow');
if(width===390)await page.screenshot({path:'mobile-review/'+version+'-'+theme+'-'+mode+'.png',fullPage:true});
}assert.deepEqual(errors,[]);await ctx.close();console.log(version,width,theme,'PASS');
}}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
