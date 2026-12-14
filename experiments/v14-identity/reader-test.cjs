const assert=require('node:assert/strict');
const {webcrypto,createHash}=require('node:crypto');
const sha=raw=>createHash('sha256').update(raw).digest('hex');
const canonical=x=>Array.isArray(x)?'['+x.map(canonical).join(',')+']':x!==null&&typeof x==='object'?'{'+Object.keys(x).sort().map(k=>JSON.stringify(k)+':'+canonical(x[k])).join(',')+'}':JSON.stringify(x);
const encoded=x=>Buffer.from(canonical(x)+'\n');
const fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {execFileSync}=require('node:child_process');
const vm=require('node:vm');
const temp=fs.mkdtempSync(path.join(os.tmpdir(),'atlas-v4-'));
const root=path.join(temp,'scale-v4-data');
const base='http://127.0.0.1/turkiye-atlasi/scale-v4-data/';
const requests=[];let corrupt=null,override=null,stall=false,fastTimeout=false;
(async()=>{
 execFileSync('python3',['experiments/v14-identity/reader_fixture.py',root],{stdio:'pipe'});
 const context={crypto:webcrypto,TextEncoder,TextDecoder,Uint8Array,URL,AbortController,clearTimeout,setTimeout:(fn,ms)=>setTimeout(fn,fastTimeout?30:ms),location:{href:'http://127.0.0.1/turkiye-atlasi/scale-demo.html'},
  fetch:async (url,options)=>{
   assert.ok(url.href.startsWith(base));
   const relative=url.href.slice(base.length);requests.push(relative);
   if(stall)return new Promise((_,reject)=>options.signal.addEventListener('abort',()=>reject(options.signal.reason),{once:true}));
   const raw=override?override(relative):fs.readFileSync(path.join(root,relative));
   return new Response(corrupt&&relative.includes(corrupt)?Buffer.from('{}'):raw);
  }};
 vm.createContext(context);vm.runInContext(fs.readFileSync('experiments/v14-identity/scale-reader-v4.js','utf8'),context);
 const api=context.AtlasScaleReaderV4,reader=await api.open();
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
 assert.equal(requests.slice(start).filter(p=>p.includes('/provinces/')).length,1);
 const multiStart=requests.length;
 const [p54a,p54b]=await Promise.all([cold.province('54'),cold.province('54')]);
 assert.equal(p54a,p54b);assert.equal(requests.length-multiStart,1);
 const after54=requests.length;
 assert.equal((await cold.resolve(id)).record.id,id);assert.equal(requests.length-after54,3);
 const ac=new AbortController(),cancelled=cold.province('06',ac.signal),survivor=cold.province('06');
 ac.abort(Error('caller_cancelled'));
 await assert.rejects(cancelled,/caller_cancelled/);assert.equal((await survivor).province,'06');
 fastTimeout=true;stall=true;
 await assert.rejects(cold.province('34'),/network_timeout/);
 stall=false;fastTimeout=false;
 assert.equal((await cold.province('34')).province,'34');

 corrupt='/data/';await assert.rejects(cold.resolve(id),/part_digest/);corrupt=null;
 const absent=await cold.resolve('synthetic:place:'+'f'.repeat(32));assert.equal(absent,null);
 await assert.rejects(cold.page('../','gezi','demo-41-1'),/province_code/);
 await assert.rejects(cold.resolve('../index.json'),/place_id/);
 corrupt='/data/';await assert.rejects(reader.page('41',group.kind,group.district,0),/part_digest/);
 corrupt='/identity/';await assert.rejects(cold.resolve(id),/part_digest/);
 corrupt='index.json';await assert.rejects(api.open(),/root_schema/);
 corrupt=null;
 const trusted='4790d362256f0e748c97c3e83faed56ebb33797302b6a546a62150ea71067c9f';
 assert.equal((await api.open(undefined,{expectedRelease:trusted})).index.release,trusted);
 await assert.rejects(api.open(undefined,{expectedRelease:'0'.repeat(64)}),/root_pin_mismatch/);
 await assert.rejects(api.open(undefined,{expectedRelease:'invalid'}),/root_pin_invalid/);
 override=relative=>{const raw=fs.readFileSync(path.join(root,relative));return relative==='index.json'?Buffer.from('{"count":0,'+raw.toString('utf8').slice(1)):raw};
 await assert.rejects(api.open(undefined,{expectedRelease:trusted}),/duplicate_json_key/);override=null;
 // A self-consistent forged identity tree points at an unlisted page.
 // Recalculate all hashes up to root without changing the province tree.
 const manifest=JSON.parse(fs.readFileSync(path.join(root,'index.json'))),original=manifest.release;
 const rawFile=p=>fs.readFileSync(path.join(root,'releases',original,p));
 const prefix=sha(id).slice(0,2),dirDesc=manifest.identity[prefix];
 const dir=JSON.parse(rawFile(dirDesc.path));
 const shardDesc=dir.parts.find(x=>x.first<=id&&id<=x.last);
 const shard=JSON.parse(rawFile(shardDesc.path)),entry=shard.entries.find(e=>e.id===id);
 const shadow=entry.page.replace(/\d{4}\.json$/,'9999.json');
 const doc=JSON.parse(rawFile(entry.page));
 doc.records=doc.records.filter(row=>row.id===id);doc.records[0].name='Sentetik Gölge';
 const shadowBytes=encoded(doc);
 Object.assign(entry,{page:shadow,page_sha256:sha(shadowBytes),page_count:1});
 const shardBytes=encoded(shard);shardDesc.sha256=sha(shardBytes);
 const dirBytes=encoded(dir);dirDesc.sha256=sha(dirBytes);
 delete manifest.release;manifest.release=sha(encoded(manifest));
 const changes=new Map([[shadow,shadowBytes],[shardDesc.path,shardBytes],[dirDesc.path,dirBytes]]);
 override=relative=>{
  if(relative==='index.json')return encoded(manifest);
  const p=relative.slice(('releases/'+manifest.release+'/').length);
  assert.ok(relative.startsWith('releases/'+manifest.release+'/'));
  return changes.get(p)||rawFile(p);
 };
 await assert.rejects(api.open(undefined,{expectedRelease:trusted}),/root_pin_mismatch/);
 const forged=await api.open();
 const rejectShadow=async()=>{
  const before=requests.length;
  await assert.rejects(forged.resolve(id),/identity_descriptor_mismatch/);
  assert.ok(!requests.slice(before).some(p=>p.endsWith('/9999.json')));
 };
 await rejectShadow();await forged.province('41');await rejectShadow();
 await forged.province('54');await rejectShadow();
 for(const code of ['01','02','03','04','05','06','07','08'])await forged.province(code);
 const evicted=requests.length;await rejectShadow();assert.ok(requests.slice(evicted).some(p=>p.includes('/provinces/41.json')));
 console.log('SCALE V4 READER PASS: 3 first view, 3 warm/4 cold, independent pin, shared LRU, caller abort, timeout and shadow rejection including eviction');
})().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>fs.rmSync(temp,{recursive:true,force:true}));
