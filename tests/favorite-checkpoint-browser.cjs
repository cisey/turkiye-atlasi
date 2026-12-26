const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const url='https://cisey.github.io/turkiye-atlasi/yerel-atlas.html';
const ref=id=>['gezi','Sakarya','d'.repeat(40),id];
const rawValue=refs=>JSON.stringify({format:'atlas-local-bookmarks-v1',refs});
const ids=raw=>JSON.parse(raw||'{"refs":[]}').refs.map(x=>x[3]).sort();
async function fixture(context){await context.route('**/*',r=>{const u=new URL(r.request().url());if(u.hostname==='cisey.github.io'&&u.pathname.endsWith('yerel-atlas.html'))return r.fulfill({path:'yerel-atlas.html',contentType:'text/html; charset=utf-8'});return r.abort()})}
async function open(context){const page=await context.newPage();page.on('dialog',d=>d.accept());await page.goto(url);await page.waitForFunction(()=>typeof mutateFavorites==='function');await page.evaluate(()=>{pinnedLoad=true});return page}
const raw=page=>page.evaluate(()=>localStorage.getItem(FKEY));
const checkpoint=page=>page.evaluate(async()=>{const db=await favoriteDB();try{return await favoriteHead(db)}finally{db.close()}});
const change=(page,r,remove=false)=>page.evaluate(({r,remove})=>toggleFavorite({ref:r},remove),{r,remove});
const converge=(pages,expected)=>Promise.all(pages.map(page=>page.waitForFunction(want=>{
 const key=refs=>JSON.stringify(refs.map(x=>x[3]).sort());
 return key(JSON.parse(localStorage.getItem(FKEY)||'{"refs":[]}').refs)===JSON.stringify(want)&&key(bookmarks)===JSON.stringify(want);
},expected,{timeout:5000})));
const waitDisk=(pages,expected)=>Promise.all(pages.map(page=>page.waitForFunction(want=>JSON.stringify(JSON.parse(localStorage.getItem(FKEY)||'{"refs":[]}').refs.map(x=>x[3]).sort())===JSON.stringify(want),expected,{timeout:5000})));
async function download(page,expression){
 const event=page.waitForEvent('download');await page.evaluate(expression);
 const dl=await event;return fs.readFileSync(await dl.path(),'utf8');
}
(async()=>{
 const b=await chromium.launch(process.env.ATLAS_CHROMIUM_EXE?{executablePath:process.env.ATLAS_CHROMIUM_EXE}:{});
 try{
  const c=await b.newContext({viewport:{width:390,height:840},serviceWorkers:'block'});await fixture(c);
  try{
   const a=await open(c),q=await open(c),pages=[a,q];
   // Existing v1 raw favorites are the initial source, not overwritten on open.
   const initial=rawValue([ref('old')]);
   await a.evaluate(s=>{localStorage.setItem(FKEY,s);readFavorites();refreshFavoriteUI()},initial);
   await converge(pages,['old']);assert.equal(await checkpoint(a),null);assert.equal(await raw(a),initial);
   // Denied initial migration preserves the exact legacy bytes and creates no head.
   await a.evaluate(()=>{const open=indexedDB.open;window.restoreInitialOpen=()=>{indexedDB.open=open};indexedDB.open=()=>{throw new DOMException('synthetic denied','SecurityError')}});
   try{assert.equal(await change(a,ref('blocked-first')),false)}finally{await a.evaluate(()=>restoreInitialOpen())}
   assert.equal(await raw(a),initial);assert.equal(await checkpoint(a),null);
   assert.equal(await change(a,ref('A')),true);await converge(pages,['A','old']);
   const committed=await checkpoint(a);assert.deepEqual(ids(committed.raw),['A','old']);
   // Deterministic reproduction of stale localStorage cache under the existing Web Lock.
   // Return an actual preceding snapshot on this one renderer, without overwriting shared storage.
   await q.evaluate(initial=>{
    let staleReads=3;const original=Storage.prototype.getItem;window.restoreGet=()=>{Storage.prototype.getItem=original};
    Storage.prototype.getItem=function(k){return this===localStorage&&k===FKEY&&staleReads-->0?initial:original.call(this,k)};
   },initial);
   try{assert.equal(await change(q,ref('B')),true)}finally{await q.evaluate(()=>restoreGet())}
   await converge(pages,['A','B','old']);assert.deepEqual(ids((await checkpoint(a)).raw),['A','B','old']);
   assert.equal(await change(q,ref('B')),true);await converge(pages,['A','B','old']);
   // Repeated actual concurrent add and remove/add pairs across two tabs.
   for(let i=0;i<32;i++){
    assert.equal(await a.evaluate(()=>mutateFavorites(()=>[])),true);await converge(pages,[]);
    await Promise.all(pages.map((p,j)=>change(p,ref(j?'B':'A'))));await converge(pages,['A','B']);
    await Promise.all([change(a,ref('A'),true),change(q,ref('D'))]);await converge(pages,['B','D']);
   }
   const final=await raw(a);assert.deepEqual(ids((await checkpoint(q)).raw),['B','D']);
   const reopened=await open(c);assert.equal(await raw(reopened),final);await reopened.close();
   // Interrupted IDB transaction before local write, after local write, and quota failure.
   for(const kind of ['before','after','quota']){
    const before=await raw(a),head=await checkpoint(a);
    await a.evaluate(kind=>{
     const put=IDBObjectStore.prototype.put,set=Storage.prototype.setItem;let tx=null,once=true;
     window.restoreFailure=()=>{IDBObjectStore.prototype.put=put;Storage.prototype.setItem=set};
     IDBObjectStore.prototype.put=function(...args){const req=put.apply(this,args);if(this.name===FSTORE){tx=this.transaction;if(kind==='before')req.addEventListener('success',()=>tx.abort(),{once:true})}return req};
     Storage.prototype.setItem=function(k,v){
      if(this===localStorage&&k===FKEY&&once){
       once=false;if(kind==='quota')throw new DOMException('synthetic quota','QuotaExceededError');
       if(kind==='after'){set.call(this,k,v);tx.abort();return}
      }
      return set.call(this,k,v);
     };
    },kind);
    try{assert.equal(await change(a,ref('never-'+kind)),false)}finally{await a.evaluate(()=>restoreFailure())}
    assert.equal(await raw(a),before);assert.deepEqual(await checkpoint(a),head);
    await converge(pages,['B','D']);
   }
   // Unsupported, denied and blocked IndexedDB must not write localStorage or claim success.
   for(const kind of ['unsupported','denied','blocked']){
    const before=await raw(a),head=await checkpoint(a);
    await a.evaluate(kind=>{
     const desc=Object.getOwnPropertyDescriptor(window,'indexedDB'),real=window.indexedDB,open=real.open;
     window.restoreDB=()=>{if(desc)Object.defineProperty(window,'indexedDB',desc);else delete window.indexedDB;real.open=open};
     if(kind==='unsupported')Object.defineProperty(window,'indexedDB',{configurable:true,value:undefined});
     else if(kind==='denied')real.open=()=>{throw new DOMException('synthetic denied','SecurityError')};
     else real.open=()=>{const result={};queueMicrotask(()=>result.onblocked?.());return result};
    },kind);
    try{assert.equal(await change(a,ref('never-'+kind)),false)}finally{await a.evaluate(()=>restoreDB())}
    assert.equal(await raw(a),before);assert.deepEqual(await checkpoint(a),head);
   }
   // A valid external/older-version edit is not silently overwritten. Both raw
   // sources can be exported, and explicitly adopting the current raw changes
   // only the checkpoint, not the existing localStorage data.
   const prior=await checkpoint(a),external=rawValue([ref('external')]);
   // If a competing old writer changes storage during an aborted transaction,
   // conditional rollback must leave that external snapshot untouched.
   await a.evaluate(external=>{
    const put=IDBObjectStore.prototype.put,set=Storage.prototype.setItem;let tx=null,once=true;
    window.restoreExternalAbort=()=>{IDBObjectStore.prototype.put=put;Storage.prototype.setItem=set};
    IDBObjectStore.prototype.put=function(...args){const r=put.apply(this,args);if(this.name===FSTORE)tx=this.transaction;return r};
    Storage.prototype.setItem=function(k,v){if(this===localStorage&&k===FKEY&&once){once=false;set.call(this,k,v);set.call(this,k,external);tx.abort();return}return set.call(this,k,v)};
   },external);
   try{assert.equal(await change(a,ref('interrupted')),false)}finally{await a.evaluate(()=>restoreExternalAbort())}
   assert.equal(await raw(a),external);assert.deepEqual(await checkpoint(a),prior);
   await waitDisk(pages,['external']);
   assert.equal(await change(a,ref('blocked')),false);
   assert.equal(await raw(a),external);assert.deepEqual(await checkpoint(a),prior);
   assert.equal(await a.evaluate(()=>favoriteCheckpointConflict),true);
   assert.deepEqual(ids(await download(a,()=>exportFavorites())),['external']);
   assert.equal(await download(a,()=>exportFavoriteCheckpoint()),prior.raw);
   await a.evaluate(()=>reconcileFavoriteCheckpoint());
   assert.equal(await raw(a),external);assert.deepEqual(ids((await checkpoint(a)).raw),['external']);
   assert.equal(await change(a,ref('new')),true);await converge(pages,['external','new']);
   // Real restoration of exact historical raw must preserve both versions.
   const restoredRaw=await raw(a);
   assert.equal(await change(a,ref('external'),true),true);await converge(pages,['new']);
   const beforeRestore=await checkpoint(a);
   await q.evaluate(s=>{localStorage.setItem(FKEY,s);readFavorites();refreshFavoriteUI()},restoredRaw);
   await converge(pages,['external','new']);
   assert.equal(await change(a,ref('must-not-overwrite')),false);
   assert.equal(await raw(a),restoredRaw);assert.deepEqual(await checkpoint(a),beforeRestore);
   assert.equal(await a.evaluate(()=>favoriteCheckpointConflict),true);
   assert.deepEqual(ids(await download(a,()=>exportFavorites())),['external','new']);
   assert.equal(await download(a,()=>exportFavoriteCheckpoint()),beforeRestore.raw);
   await a.evaluate(()=>reconcileFavoriteCheckpoint());
   assert.equal(await raw(a),restoredRaw);
   assert.deepEqual(ids((await checkpoint(a)).raw),['external','new']);
   // Import using the original v1 format, duplicate references don't multiply.
   await a.evaluate(()=>openFavorites());
   await a.locator('#import-favs').setInputFiles({name:'synthetic.json',mimeType:'application/json',buffer:Buffer.from(rawValue([ref('external'),ref('extra'),ref('extra')]))});
   await converge(pages,['external','extra','new']);
   // Import opens a fixture view with blocked source loading; restore only the
   // synthetic pinned-load gate before exercising direct toggleFavorite calls.
   await a.evaluate(()=>{pinnedLoad=true});
   // Adoption preserves the exact valid restored bytes, including formatting.
   const pretty=JSON.stringify({format:'atlas-local-bookmarks-v1',refs:[ref('pretty')]},null,2);
   await q.evaluate(s=>{localStorage.setItem(FKEY,s);readFavorites();refreshFavoriteUI()},pretty);
   await converge(pages,['pretty']);
   assert.equal(await change(a,ref('blocked-pretty')),false);
   await download(a,()=>exportFavoriteCheckpoint());
   await a.evaluate(()=>reconcileFavoriteCheckpoint());
   assert.equal(await raw(a),pretty);assert.equal((await checkpoint(a)).raw,pretty);
   assert.equal(await change(a,ref('after-pretty')),true);await converge(pages,['after-pretty','pretty']);
   // Missing legacy key is an explicit empty list, not a fabricated raw write.
   await q.evaluate(()=>{localStorage.removeItem(FKEY);readFavorites();refreshFavoriteUI()});await converge(pages,[]);
   assert.equal(await change(a,ref('blocked-null')),false);
   await download(a,()=>exportFavoriteCheckpoint());await a.evaluate(()=>reconcileFavoriteCheckpoint());
   assert.equal(await raw(a),null);assert.equal((await checkpoint(a)).raw,null);
   // A subsequent old restoration must preserve the adopted empty checkpoint;
   // its downloadable representation remains a valid v1 empty JSON document.
   await q.evaluate(s=>{localStorage.setItem(FKEY,s);readFavorites();refreshFavoriteUI()},pretty);await converge(pages,['pretty']);
   assert.equal(await change(a,ref('blocked-empty')),false);
   assert.deepEqual(ids(await download(a,()=>exportFavoriteCheckpoint())),[]);
   await q.evaluate(()=>{localStorage.removeItem(FKEY);readFavorites();refreshFavoriteUI()});await converge(pages,[]);
   assert.equal(await change(a,ref('after-null')),true);await converge(pages,['after-null']);
   const safe=await checkpoint(a);await a.evaluate(()=>localStorage.setItem(FKEY,'broken-json'));
   assert.equal(await change(a,ref('never-corrupt')),false);assert.equal(await raw(a),'broken-json');
   assert.deepEqual(await checkpoint(a),safe);
   assert.equal(await download(a,()=>exportFavorites()),'broken-json');
   assert.equal(await download(a,()=>exportFavoriteCheckpoint()),safe.raw);
   assert.equal(await a.evaluate(()=>storageBlocked),true);
   assert.equal(await a.locator('#reconcile-favs').isVisible(),false);
   console.log('Favorite checkpoint: migration, deterministic stale cache, 64 concurrent pairs, duplicate/clear/import, interrupted transactions, quota/unsupported/denied/blocked IndexedDB, conflict/recovery and corrupt backup PASS');
  }finally{await c.close()}
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
