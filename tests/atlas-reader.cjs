const assert=require('node:assert/strict');
const {webcrypto,createHash}=require('node:crypto');
const vm=require('node:vm'),fs=require('node:fs');
const sha=raw=>createHash('sha256').update(raw).digest('hex');
const bytes=x=>Buffer.from(JSON.stringify(x));
const release='a'.repeat(64),base='http://127.0.0.1/turkiye-atlasi/data/';
const path='iller/41/gezi/0000.json';
function row(n,tier=1){
 const r={id:'place:'+n.toString(16).padStart(32,'0'),name:'Test mekânı '+n,type:'gezi',category:'müze',province_code:'41',district_id:null,district_name:null,location_tier:tier,lat:tier>=2?40.7:null,lon:tier>=2?29.9:null,access_points:tier===3?[{id:'door',mode:'walking',role:'entrance',lat:40.701,lon:29.901,evidence:'https://example.invalid/door'},{id:'exit',mode:'driving',role:'exit',lat:40.702,lon:29.902,evidence:'https://example.invalid/exit'}]:[],attributes:{muzekart:null},links:{source_url:'https://example.invalid/source',official_url:null,maps_url:null},aliases:[{source:'test',source_id:String(n)}]};
 const dep={source:'test',source_id:String(n),revision:'test-revision',license:'test',attribution:null,verified_on:'2026-12-14',evidence_url:'https://example.invalid/evidence'};
 const fields=Object.fromEntries(['id','name','type','category','province_code','location_tier','access_points','aliases','links.source_url',...(tier>=2?['lat','lon']:[])].map(k=>[k,[dep]]));
 r.provenance={fields,rule_version:'1.0.0',adapter_commit:'b'.repeat(40)};return r;
}
function fixture(records){
 const part=bytes({format:'atlas-data-v1',release,publication_approved:true,province_code:'41',type:'gezi',records});
 const index=bytes({format:'atlas-data-v1',release,generated_on:'2026-12-14',publication_approved:true,parts:[{province_code:'41',type:'gezi',path,sha256:sha(part),count:records.length,bytes:part.length}]});
 return {part,index,pin:release+':'+sha(index)};
}
(async()=>{
 let f=fixture([row(1),row(2,2),row(3,3)]),requests=0,corrupt=false;
 const c={crypto:webcrypto,TextEncoder,TextDecoder,Uint8Array,URL,AbortController,setTimeout,clearTimeout,location:{href:'http://127.0.0.1/turkiye-atlasi/kesfet.html'},fetch:async(url,opts)=>{requests++;assert.equal(opts.redirect,'error');assert.ok(url.href.startsWith(base));if(url.href===base+'index.json')return new Response(f.index);assert.equal(url.href,base+'releases/'+release+'/'+path);return new Response(corrupt?Buffer.from('{}'):f.part)}};
 vm.createContext(c);vm.runInContext(fs.readFileSync('js/atlas-reader.js','utf8'),c);
 const api=c.AtlasReader;
 await assert.rejects(api.open(null),/release_pin_required/);assert.equal(requests,0);
 await assert.rejects(api.open(release+':'+ '0'.repeat(64)),/manifest_digest/);
 const reader=await api.open(f.pin),records=await reader.part(path);assert.equal(records.length,3);assert.ok(Object.isFrozen(records[0]));
 assert.equal(api.actions(records[0]).length,1);
 assert.equal(api.actions(records[1]).length,2);assert.ok(!api.actions(records[1]).some(a=>a.href.includes('/dir/')));
 const actions=api.actions(records[2]);assert.equal(actions.length,3);assert.ok(actions[2].href.includes('travelmode=walking'));assert.ok(!actions.some(a=>a.href.includes('travelmode=driving')));
 corrupt=true;await assert.rejects(reader.part(path),/part_digest/);corrupt=false;
 for(const [modify,reason] of [
  [r=>r.lat=40.7,/record_point/],
  [r=>delete r.provenance.fields.name,/provenance_coverage/],
  [r=>r.links.source_url='javascript:alert(1)',/links/],
  [r=>r.id='synthetic:place:'+'a'.repeat(32),/record_shape/],
  [r=>r.access_points=[{id:'exit',mode:'driving',role:'exit',lat:40,lon:30,evidence:'https://example.invalid'}],/access_tier/]
 ]){
  const r=row(1);modify(r);f=fixture([r]);const rd=await api.open(f.pin);await assert.rejects(rd.part(path),reason);
 }
 f=fixture([row(1),row(1)]);await assert.rejects((await api.open(f.pin)).part(path),/duplicate_place/);
 assert.throws(()=>api.parseJSON('{"x":1,"x":2}'),/duplicate_json_key/);
 console.log('ATLAS DATA V1 PASS: release pin, part digest, field lineage, three action tiers, duplicate and unsafe data rejection');
})().catch(e=>{console.error(e);process.exitCode=1});

// Compiler uses the same reader validator and validates the entire release before writing.
const compiler=require('../scripts/atlas-compiler.cjs');
function compilerFixture(rows){
 const events=rows.flatMap(r=>[{op:'allocate',id:r.id,evidence_url:'https://example.invalid/decision'},...r.aliases.map(alias=>({op:'attach',id:r.id,alias,evidence_url:'https://example.invalid/decision'}))]);
 const recordsRaw=bytes({format:'atlas-approved-records-v1',records:rows}),registryRaw=bytes({format:'atlas-identity-v1',events});
 const approvalRaw=bytes({format:'atlas-release-approval-v1',records_sha256:sha(recordsRaw),registry_sha256:sha(registryRaw),publication_approved:true,generated_on:'2026-12-14',evidence_url:'https://example.invalid/decision'});
 return {recordsRaw,registryRaw,approvalRaw};
}
function compilerTest(){
 const a=row(1),b=row(2);b.province_code='54';
 const input=compilerFixture([a,b]),out=compiler.compile(input),again=compiler.compile(input);
 assert.equal(out.pin,again.pin);assert.equal(out.files.size,3);
 const manifest=JSON.parse(out.files.get('index.json'));
 assert.equal(manifest.parts.length,2);
 for(const p of manifest.parts){const raw=out.files.get('releases/'+out.release+'/'+p.path);assert.equal(sha(raw),p.sha256);assert.equal(raw.length,p.bytes)}
 assert.throws(()=>compiler.compile({...input,approvalRaw:bytes({publication_approved:false})}),/approval_required/);
 assert.throws(()=>compiler.compile({...input,recordsRaw:bytes({format:'atlas-institution-review-v1',records:[a]})}),/input_schema/);
 const duplicate=row(3);duplicate.province_code='54';duplicate.aliases=a.aliases;
 assert.throws(()=>compiler.compile(compilerFixture([a,duplicate])),/registry_alias_reserved/);
 const moved=row(1);moved.province_code='54';moved.category='tarihi konak';
 const updated=compilerFixture([moved]);const result=compiler.compile({...updated,previousRegistryRaw:updated.registryRaw});assert.equal(JSON.parse(result.files.get('releases/'+result.release+'/iller/54/gezi/0000.json')).records[0].id,a.id);
 const ledger=JSON.parse(input.registryRaw),next=compiler.allocate(ledger,'https://example.invalid/decision');
 compiler.assertAppendOnly(ledger,next);assert.throws(()=>compiler.assertAppendOnly(next,ledger),/registry_history_changed/);
 const retired={...ledger,events:[...ledger.events,{op:'retire',id:a.id,evidence_url:'https://example.invalid/decision'},{op:'attach',id:b.id,alias:a.aliases[0],evidence_url:'https://example.invalid/decision'}]};
 assert.throws(()=>compiler.registry(retired),/registry_alias_reserved/);
 const many=compilerFixture(Array.from({length:300},(_,i)=>row(i+10)));
 assert.ok(many.recordsRaw.length>256*1024);
 const large=compiler.compile(many),largeManifest=JSON.parse(large.files.get('index.json'));
 assert.equal(largeManifest.parts.reduce((n,p)=>n+p.count,0),300);
 assert.ok(largeManifest.parts.length>1&&largeManifest.parts.every(p=>p.bytes<=256*1024&&p.count<=250));
 console.log('ATLAS COMPILER PASS: deterministic package, whole-release identity, approval digest, append-only registry');
}
compilerTest();
