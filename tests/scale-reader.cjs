const assert=require('node:assert/strict');
const {webcrypto}=require('node:crypto');
const fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {execFileSync}=require('node:child_process');
const vm=require('node:vm');
const temp=fs.mkdtempSync(path.join(os.tmpdir(),'atlas-v3-'));
const root=path.join(temp,'scale-preview-data');
const base='http://127.0.0.1/turkiye-atlasi/scale-preview-data/';
const requests=[];let corrupt=null,stall=false,fastTimeout=false,duplicateRoot=false;
(async()=>{
 execFileSync('python3',['-m','scripts.scale_release',root,'--count','10000'],{stdio:'pipe'});
 const context={crypto:webcrypto,TextEncoder,TextDecoder,Uint8Array,URL,AbortController,clearTimeout,setTimeout:(fn,ms)=>setTimeout(fn,fastTimeout?30:ms),location:{href:'http://127.0.0.1/turkiye-atlasi/scale-demo.html'},
  fetch:async (url,options)=>{
   assert.ok(url.href.startsWith(base));
   const relative=url.href.slice(base.length);requests.push(relative);
   if(stall)return new Promise((_,reject)=>options.signal.addEventListener('abort',()=>reject(options.signal.reason),{once:true}));
   const raw=fs.readFileSync(path.join(root,relative));
   if(duplicateRoot&&relative==='index.json')return new Response('{"count":0,'+raw.toString('utf8').slice(1));
   return new Response(corrupt&&relative.includes(corrupt)?Buffer.from('{}'):raw);
  }};
 vm.createContext(context);vm.runInContext(fs.readFileSync('js/scale-reader.js','utf8'),context);
 const api=context.AtlasScaleReader,reader=await api.open();
 assert.equal(reader.index.count,10000);assert.equal(requests.length,1);
 // Strict JSON must reject duplicate keys even when the final value is valid.
 for(const bad of ['{"x":1,"x":2}',String.raw`{"outer":[{"x":1,"\u0078":2}]}`,'{"x":1e999}','[1,]','{"x":01}']){
  assert.throws(()=>api.parseJSON(bad),/duplicate_json_key|json_number|json_syntax/);
 }
 assert.throws(()=>api.parseJSON('['.repeat(66)+'0'+']'.repeat(66)),/json_depth/);
 assert.equal(api.parseJSON('{"x":40.0,"y":1e2,"label":"Sentetik \\"örnek\\""}').x,40);
 assert.equal(api.parseJSON('{"a":{"x":1},"b":{"x":2}}').b.x,2);

 assert.ok(Object.isFrozen(reader.index));
 const directory=await reader.province('41');
 const group=directory.groups[0];
 const first=await reader.page('41',group.kind,group.district,0);
 assert.equal(requests.length,3);assert.ok(first.records.length>0&&first.records.length<=250);
 assert.ok(Object.isFrozen(first.records[0]));
 const id=first.records[0].id;
 const before=requests.length;
 const hit=await reader.resolve(id);
 assert.equal(hit.record.id,id);assert.equal(requests.length-before,3);
 const cold=await api.open(),start=requests.length;
 assert.equal((await cold.resolve(id)).record.id,id);
 assert.equal(requests.length-start,4);
 // Multiple verified provinces remain cached and parallel callers coalesce.
 const multiStart=requests.length;
 const [p54a,p54b]=await Promise.all([cold.province('54'),cold.province('54')]);
 assert.equal(p54a,p54b);assert.equal(requests.length-multiStart,1);
 const after54=requests.length;
 assert.equal((await cold.resolve(id)).record.id,id);
 assert.equal(requests.length-after54,3);
 // A cancelled caller cannot cancel another caller's shared province request.
 const ac=new AbortController(),cancelled=cold.province('06',ac.signal),survivor=cold.province('06');
 ac.abort(Error('caller_cancelled'));
 await assert.rejects(cancelled,/caller_cancelled/);assert.equal((await survivor).province,'06');
 fastTimeout=true;stall=true;
 await assert.rejects(cold.province('34'),/network_timeout/);
 stall=false;fastTimeout=false;
 assert.equal((await cold.province('34')).province,'34');
 const absent=await cold.resolve('synthetic:place:'+'f'.repeat(32));assert.equal(absent,null);
 await assert.rejects(cold.page('../','gezi','demo-41-1'),/province_code/);
 await assert.rejects(cold.resolve('../index.json'),/place_id/);
 corrupt='/data/';await assert.rejects(reader.page('41',group.kind,group.district,0),/part_digest/);
 corrupt='/identity/';await assert.rejects(cold.resolve(id),/part_digest/);
 corrupt='index.json';await assert.rejects(api.open(),/root_schema/);
 corrupt=null;
 duplicateRoot=true;await assert.rejects(api.open(),/duplicate_json_key/);duplicateRoot=false;
 const trusted='8dae068342623460bb974847e3b53d63b4c71a5c28659c08d092ac127d44d4b0';
 assert.equal((await api.open(undefined,{expectedRelease:trusted})).index.release,trusted);
 await assert.rejects(api.open(undefined,{expectedRelease:'0'.repeat(64)}),/root_pin_mismatch/);
 await assert.rejects(api.open(undefined,{expectedRelease:'invalid'}),/root_pin_invalid/);
 console.log('SCALE READER PASS: 3 first view reads, 3 warm/4 cold identity reads, hash rejection, bounds, shared LRU cache, caller abort, timeout');
})().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>fs.rmSync(temp,{recursive:true,force:true}));
