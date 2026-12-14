const assert=require('node:assert/strict');
const {webcrypto,createHash}=require('node:crypto');
const {readFileSync}=require('node:fs');
const vm=require('node:vm');
const context={crypto:webcrypto,TextEncoder,TextDecoder,Uint8Array,URL,location:{href:'http://localhost/atlas/yolculuk.html'}};
vm.createContext(context);
for(const file of ['js/scale-reader.js','js/corridor.js'])vm.runInContext(readFileSync(file,'utf8'),context);
const api=context.AtlasCorridor;
const release='a'.repeat(64);
const index={release,count:6,provinces:{'41':{count:3},'54':{count:3}}};
const pages=[
 ['41','gezi','demo-41-1',0,1,4000000,3000000,4000000,3000000],
 ['41','gezi','demo-41-1',1,1,4000000,3010000,4000000,3010000],
 ['41','sarj','demo-41-1',0,1,4000000,3020000,4000000,3020000],
 ['54','gezi','demo-54-1',0,1,4000000,3030000,4000000,3030000],
 ['54','sarj','demo-54-1',0,1,4000000,3040000,4000000,3040000],
 ['54','gezi','demo-54-1',1,1,4200000,4000000,4200000,4000000]
];
const doc={format:'atlas-synthetic-corridor-v1',synthetic:true,publication_approved:false,release,count:6,pages};
function bytes(x){return new TextEncoder().encode(JSON.stringify(x))}
function hash(b){return createHash('sha256').update(b).digest('hex')}
(async()=>{
 const raw=bytes(doc),verified=await api.open(raw,index,hash(raw));
 const points=[{lat:40,lon:30},{lat:40,lon:30.5}];
 const all=api.select(verified,points,5);
 assert.equal(all.candidatePages,5);assert.equal(all.selected.length,4);assert.equal(all.omittedPages,1);assert.equal(all.complete,false);
 const only=api.select(verified,points,5,'sarj');
 assert.equal(only.selected.length,2);assert.equal(only.omittedPages,0);
 const excluded=api.select(verified,points,5,'',[api.key(verified[0])]);
 assert.equal(excluded.selected.length,3);assert.equal(excluded.candidatePages,4);
 assert.equal(api.select(verified,points,5,'',[...verified.slice(0,4).map(api.key)]).selected.length,0);
 await assert.rejects(api.open(raw,index,'0'.repeat(64)),/corridor_digest/);
 const bad=bytes({...doc,pages:pages.slice(0,-1)});await assert.rejects(api.open(bad,index,hash(bad)),/corridor_count/);
 const dup=bytes({...doc,pages:[...pages.slice(0,-1),pages[0]]});await assert.rejects(api.open(dup,index,hash(dup)),/corridor_duplicate/);
 await assert.rejects(api.open(raw,{...index,release:'b'.repeat(64)},hash(raw)),/corridor_schema/);
 assert.throws(()=>api.select(verified,points,100),/corridor_selection/);
 console.log('CORRIDOR INDEX PASS: pin, coverage, category, route bounds, page budget, exclusions');
})().catch(e=>{console.error(e);process.exitCode=1});
