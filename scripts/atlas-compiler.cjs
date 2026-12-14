/* atlas-data-v1 offline compiler. No network, no publication or shell changes. */
'use strict';
const {createHash,randomUUID}=require('node:crypto');
const fs=require('node:fs'), path=require('node:path');
require('../js/atlas-reader.js');
const {parseJSON,validateRecord}=globalThis.AtlasReader;
const sha=b=>createHash('sha256').update(b).digest('hex');
const bytes=v=>Buffer.from(JSON.stringify(v)+'\n','utf8');
const check=(ok,reason)=>{if(!ok)throw Error(reason)};
const exact=(x,k)=>x&&typeof x==='object'&&!Array.isArray(x)&&Object.keys(x).length===k.length&&k.every(a=>Object.hasOwn(x,a));
const text=x=>typeof x==='string'&&x.length>0&&x.length<=512&&x===x.trim()&&!/\p{C}/u.test(x);
const id=x=>typeof x==='string'&&/^place:[a-f0-9]{32}$/.test(x);
const kinds=['gezi','lezzet','akaryakit','sarj'];
const key=a=>JSON.stringify([a.source,a.source_id]);
const validAlias=a=>exact(a,['source','source_id'])&&text(a.source)&&text(a.source_id);
const evidence=x=>text(x)&&/^https:\/\//.test(x)&&(()=>{try{const u=new URL(x);return !u.username&&!u.password&&!/\s/u.test(x)}catch{return false}})();
const date=x=>typeof x==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(x)&&Number.isFinite(Date.parse(x))&&new Date(x).toISOString().slice(0,10)===x;
// Append-only identity decisions. Aliases cannot be reassigned, even when an ID is retired.
// No heuristic matching by name, QID candidate, coordinates or category.
function registry(doc){
 check(exact(doc,['format','events'])&&doc.format==='atlas-identity-v1'&&Array.isArray(doc.events),'registry_schema');
 const places=new Map(),owners=new Map();
 for(const e of doc.events){
  check(e&&id(e.id)&&evidence(e.evidence_url),'registry_evidence');
  if(e.op==='allocate'){
   check(exact(e,['op','id','evidence_url'])&&!places.has(e.id),'registry_allocate');
   places.set(e.id,{active:true,aliases:new Map()});
  }else{
   const p=places.get(e.id);check(p&&p.active,'registry_inactive');
   if(e.op==='attach'){
    check(exact(e,['op','id','alias','evidence_url'])&&validAlias(e.alias),'registry_alias');
    const k=key(e.alias);check(!owners.has(k),'registry_alias_reserved');
    owners.set(k,e.id);p.aliases.set(k,e.alias);
   }else if(e.op==='retire'){
    check(exact(e,['op','id','evidence_url']),'registry_retire');p.active=false;
   }else throw Error('registry_operation');
  }
 }
 return {places,owners};
}
function allocate(doc,evidence_url){
 registry(doc);check(evidence(evidence_url),'registry_evidence');
 const next={format:doc.format,events:[...doc.events,{op:'allocate',id:'place:'+randomUUID().replace(/-/g,''),evidence_url}]};
 registry(next);return next;
}
function assertAppendOnly(previous,next){
 registry(previous);registry(next);
 check(next.events.length>=previous.events.length&&previous.events.every((e,i)=>bytes(e).equals(bytes(next.events[i]))),'registry_history_changed');
}
// Explicit human decision bound to exact input and registry bytes. This checks structure,
// not authorization or accuracy of the external evidence. D-01/D-06 and release review remain external.
function compile({recordsRaw,registryRaw,approvalRaw,previousRegistryRaw}){
 const decode=(b,limit=32*1024*1024)=>{check(b.byteLength<=limit,'compiler_input_budget');return parseJSON(new TextDecoder('utf-8',{fatal:true}).decode(b),limit)};
 const input=decode(recordsRaw),ledger=decode(registryRaw),approval=decode(approvalRaw,16*1024);
 check(exact(input,['format','records'])&&input.format==='atlas-approved-records-v1'&&Array.isArray(input.records)&&input.records.length>0&&input.records.length<=5000,'input_schema');
 check(exact(approval,['format','records_sha256','registry_sha256','publication_approved','generated_on','evidence_url'])&&approval.format==='atlas-release-approval-v1'&&approval.publication_approved===true&&approval.records_sha256===sha(recordsRaw)&&approval.registry_sha256===sha(registryRaw)&&date(approval.generated_on)&&evidence(approval.evidence_url),'approval_required');
 const {places}=registry(ledger);
 if(previousRegistryRaw)assertAppendOnly(decode(previousRegistryRaw),ledger);
 const ids=new Set(),aliases=new Set(),groups=new Map();
 for(const r of input.records){
  check(r&&kinds.includes(r.type)&&typeof r.province_code==='string'&&/^(0[1-9]|[1-7][0-9]|8[01])$/.test(r.province_code),'record_group');
  validateRecord(r,{type:r.type,province_code:r.province_code});
  check(!ids.has(r.id),'duplicate_place');ids.add(r.id);
  const p=places.get(r.id);check(p&&p.active&&p.aliases.size===r.aliases.length,'registry_binding');
  for(const a of r.aliases){const k=key(a);check(p.aliases.has(k)&&!aliases.has(k),'registry_binding');aliases.add(k)}
  const group=r.province_code+'/'+r.type;
  if(!groups.has(group))groups.set(group,[]);
  groups.get(group).push(r);
 }
 const release=sha(bytes({records:sha(recordsRaw),registry:sha(registryRaw),approval:sha(approvalRaw)}));
 const files=new Map(),parts=[];
 for(const group of [...groups.keys()].sort()){
  const [province_code,type]=group.split('/');
  const rows=groups.get(group).sort((a,b)=>a.id.localeCompare(b.id));
  let chunk=[],n=0;
  const pack=records=>bytes({format:'atlas-data-v1',release,publication_approved:true,province_code,type,records});
  function flush(){
   if(!chunk.length)return;
   const raw=pack(chunk),relative='iller/'+group+'/'+String(n++).padStart(4,'0')+'.json';
   check(raw.length<=256*1024&&n<=10000,'part_budget');
   files.set('releases/'+release+'/'+relative,raw);
   parts.push({province_code,type,path:relative,sha256:sha(raw),count:chunk.length,bytes:raw.length});
   chunk=[];
  }
  for(const r of rows){
   if(chunk.length===250||pack([...chunk,r]).length>256*1024)flush();
   check(pack([r]).length<=256*1024,'record_budget');chunk.push(r);
  }
  flush();
 }
 const index=bytes({format:'atlas-data-v1',release,generated_on:approval.generated_on,publication_approved:true,parts});
 check(parts.length<=324&&index.length<=100*1024,'manifest_budget');
 files.set('index.json',index);
 return {release,pin:release+':'+sha(index),files};
}
// Output must be a fresh local directory. Never overwrite a release or edit an HTML pin.
function writeLocal(bundle,output){
 const target=path.resolve(output);fs.mkdirSync(target,{recursive:false});
 try{for(const [relative,raw] of bundle.files){
  const file=path.join(target,relative);fs.mkdirSync(path.dirname(file),{recursive:true});fs.writeFileSync(file,raw,{flag:'wx'});
 }}catch(e){fs.rmSync(target,{recursive:true,force:true});throw e}
}
if(require.main===module){
 const [records,reg,approval,output,previous]=process.argv.slice(2);
 if(!records||!reg||!approval||!output)throw Error('usage: node scripts/atlas-compiler.cjs RECORDS REGISTRY APPROVAL NEW_OUTPUT [PREVIOUS_REGISTRY]');
 const bundle=compile({recordsRaw:fs.readFileSync(records),registryRaw:fs.readFileSync(reg),approvalRaw:fs.readFileSync(approval),previousRegistryRaw:previous?fs.readFileSync(previous):undefined});
 writeLocal(bundle,output);
 console.log('Local package only; pin not installed:',bundle.pin);
}
module.exports={registry,allocate,assertAppendOnly,compile,writeLocal};
