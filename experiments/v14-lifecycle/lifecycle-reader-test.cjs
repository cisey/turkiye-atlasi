const assert=require('node:assert/strict');
const {webcrypto}=require('node:crypto');
const fs=require('node:fs'),os=require('node:os'),path=require('node:path'),vm=require('node:vm');
const {execFileSync}=require('node:child_process');
const temp=fs.mkdtempSync(path.join(os.tmpdir(),'atlas-lifecycle-'));
const base='http://127.0.0.1/turkiye-atlasi/';
(async()=>{
 const fixture=JSON.parse(execFileSync('python3',['experiments/v14-lifecycle/lifecycle_fixture.py',temp],{encoding:'utf8'}));
 const {ids,...pins}=fixture;
 let corrupt=null,missing=null;const requests=[];
 const ctx={crypto:webcrypto,TextEncoder,TextDecoder,Uint8Array,URL,AbortController,setTimeout,clearTimeout,
  location:{href:base+'demo.html'},fetch:async url=>{
   assert.ok(url.href.startsWith(base));const rel=url.href.slice(base.length);requests.push(rel);
   if(missing&&rel.includes(missing))return new Response('missing',{status:404});
   return new Response(corrupt&&rel.includes(corrupt)?Buffer.from('{}'):fs.readFileSync(path.join(temp,rel)));
  }};
 vm.createContext(ctx);
 for(const file of ['js/scale-reader.js','experiments/v14-lifecycle/lifecycle-reader.js'])vm.runInContext(fs.readFileSync(file,'utf8'),ctx);
 const api=ctx.AtlasLifecycleReader;
 await assert.rejects(api.open(),/lifecycle_pin_required/);
 assert.equal(requests.length,0);
 await assert.rejects(api.open(undefined,{...pins,expectedDataRelease:'0'.repeat(64)}),/root_pin_mismatch/);
 await assert.rejects(api.open(undefined,{...pins,expectedRelease:'0'.repeat(64)}),/lifecycle_pin_mismatch/);
 const reader=await api.open(undefined,pins);
 const active=await reader.resolve(ids[2]);assert.equal(active.status,'active');assert.equal(active.record.id,ids[2]);assert.ok(Object.isFrozen(active.record));
 for(const id of ids.slice(0,2)){
  const r=await reader.resolve(id);assert.equal(r.status,'redirect_review');assert.equal(r.target_id,ids[2]);assert.equal(r.record.id,ids[2]);
 }
 const retired=await reader.resolve(ids[3]);assert.equal(retired.status,'redirect_retired');assert.equal(retired.target_id,ids[4]);assert.equal(retired.record,undefined);
 assert.equal((await reader.resolve(ids[4])).status,'tombstone');
 assert.equal((await reader.resolve(ids[5])).status,'tombstone');
 assert.equal((await reader.resolve('synthetic:place:'+'f'.repeat(32))).status,'unknown');
 await assert.rejects(reader.resolve('../'),/place_id/);
 corrupt='/lifecycle/';await assert.rejects(reader.resolve(ids[0]),/lifecycle_digest/);corrupt=null;
 missing='/lifecycle/';await assert.rejects(reader.resolve(ids[0]),/lifecycle_http_404/);missing=null;
 missing='/data/';await assert.rejects(reader.resolve(ids[2]),/http_404/);missing=null;
 assert.equal((await reader.resolve(ids[0])).status,'redirect_review');
 console.log('LIFECYCLE READER PASS: both pins, active, redirect review, retired target, tombstone, unknown, hash/network failure');
})().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>fs.rmSync(temp,{recursive:true,force:true}));
