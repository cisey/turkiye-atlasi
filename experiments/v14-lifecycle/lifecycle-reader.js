/* Isolated synthetic lifecycle resolver. No storage writes or automatic redirects. */
(() => {
'use strict';
const FORMAT='atlas-synthetic-lifecycle-v1', HEX=/^[a-f0-9]{64}$/, ID=/^synthetic:place:[a-f0-9]{32}$/;
const lock=['format','synthetic','publication_approved'];
const check=(ok,code)=>{if(!ok)throw Error(code)};
const object=x=>x!==null&&typeof x==='object'&&!Array.isArray(x);
const exact=(x,keys)=>object(x)&&Object.keys(x).length===keys.length&&keys.every(k=>Object.hasOwn(x,k));
const idOK=x=>typeof x==='string'&&ID.test(x);
const hex=x=>typeof x==='string'&&HEX.test(x);
const count=x=>Number.isInteger(x)&&x>=0&&x<=400000;
const encoder=new TextEncoder(), decoder=new TextDecoder('utf-8',{fatal:true});
const hash=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
const bucket=async id=>(await hash(encoder.encode(id))).slice(0,2);
const canonical=x=>Array.isArray(x)?'['+x.map(canonical).join(',')+']':object(x)?'{'+Object.keys(x).sort().map(k=>JSON.stringify(k)+':'+canonical(x[k])).join(',')+'}':JSON.stringify(x);
const locked=x=>object(x)&&x.format===FORMAT&&x.synthetic===true&&x.publication_approved===false;
function freeze(x){if(object(x)||Array.isArray(x)){Object.values(x).forEach(freeze);Object.freeze(x)}return x}
function descriptor(d,path,extra=[]){check(exact(d,['path','sha256','count',...extra])&&d.path===path&&hex(d.sha256)&&count(d.count)&&d.count>0,'lifecycle_descriptor')}
const base=new URL('./lifecycle-preview-data/',location.href);
async function read(path,limit,signal){
 const url=new URL(path,base);check(url.origin===base.origin&&url.href.startsWith(base.href),'lifecycle_path');
 const c=new AbortController(),abort=()=>c.abort(signal?.reason);
 if(signal?.aborted)abort();else signal?.addEventListener('abort',abort,{once:true});
 const timer=setTimeout(()=>c.abort(Error('lifecycle_timeout')),15000);
 try{
  if(c.signal.aborted)throw c.signal.reason;
  const res=await fetch(url,{cache:'no-cache',redirect:'error',signal:c.signal});
  check(res.ok,'lifecycle_http_'+res.status);
  const stream=res.body?.getReader();check(stream,'lifecycle_body');
  let size=0;const chunks=[];
  try{while(true){const {value,done}=await stream.read();if(done)break;size+=value.length;check(size<=limit,'lifecycle_budget');chunks.push(value)}}finally{stream.cancel().catch(()=>{})}
  if(c.signal.aborted)throw c.signal.reason;
  const raw=new Uint8Array(size);let offset=0;
  for(const bytes of chunks){raw.set(bytes,offset);offset+=bytes.length}
  return raw;
 }catch(e){if(c.signal.aborted)throw c.signal.reason;throw e}
 finally{clearTimeout(timer);signal?.removeEventListener('abort',abort)}
}
// All lifecycle fields are integers, ASCII strings, booleans or null.
// Exact canonical bytes reject duplicate keys and noncanonical encoding.
function parse(raw){
 const text=decoder.decode(raw),doc=AtlasScaleReader.parseJSON(text);
 check(canonical(doc)+'\n'===text,'lifecycle_encoding');return doc;
}
async function open(signal,{expectedRelease,expectedDataRelease}={}){
 // Pins must be provided by a trusted shell, never read from the sidecar.
 check(hex(expectedRelease)&&hex(expectedDataRelease),'lifecycle_pin_required');
 check(globalThis.AtlasScaleReader?.open,'lifecycle_data_reader');
 const data=await AtlasScaleReader.open(signal,{expectedRelease:expectedDataRelease});
 const root=parse(await read('index.json',100*1024,signal));
 check(locked(root)&&exact(root,[...lock,'data_release','ledger_sha256','active_count','inactive_count','buckets','release'])&&hex(root.release)&&hex(root.ledger_sha256)&&root.data_release===expectedDataRelease&&count(root.active_count)&&count(root.inactive_count)&&root.active_count+root.inactive_count<=400000&&root.active_count===data.index.count&&object(root.buckets),'lifecycle_root');
 const copy={...root};delete copy.release;
 check(await hash(encoder.encode(canonical(copy)+'\n'))===root.release&&root.release===expectedRelease,'lifecycle_pin_mismatch');
 let total=0;
 for(const [prefix,d] of Object.entries(root.buckets)){check(/^[0-9a-f]{2}$/.test(prefix),'lifecycle_bucket');descriptor(d,'lifecycle/'+prefix+'/index.json');total+=d.count}
 check(total===root.inactive_count,'lifecycle_count');freeze(root);
 async function part(d,signal){
  const raw=await read('releases/'+root.release+'/'+d.path,256*1024,signal);
  check(await hash(raw)===d.sha256,'lifecycle_digest');
  const doc=parse(raw);check(locked(doc),'lifecycle_lock');return doc;
 }
 async function inactive(id,signal){
  const prefix=await bucket(id),d=root.buckets[prefix];if(!d)return null;
  const dir=await part(d,signal);
  check(exact(dir,[...lock,'bucket','parts'])&&dir.bucket===prefix&&Array.isArray(dir.parts)&&dir.parts.length>0,'lifecycle_directory');
  let count=0,last='',chosen=null;
  dir.parts.forEach((p,n)=>{
   descriptor(p,'lifecycle/'+prefix+'/'+String(n).padStart(4,'0')+'.json',['first','last']);
   check(p.count<=250&&idOK(p.first)&&idOK(p.last)&&p.first<=p.last&&p.first>last,'lifecycle_range');
   count+=p.count;last=p.last;if(p.first<=id&&id<=p.last)chosen=p;
  });
  check(count===d.count,'lifecycle_count');if(!chosen)return null;
  const shard=await part(chosen,signal);
  check(exact(shard,[...lock,'bucket','entries'])&&shard.bucket===prefix&&Array.isArray(shard.entries)&&shard.entries.length===chosen.count,'lifecycle_entries');
  last='';let found=null;
  for(const e of shard.entries){
   check(exact(e,['id','status','target_id','target_status'])&&idOK(e.id)&&e.id>last&&await bucket(e.id)===prefix,'lifecycle_entry');
   check(e.status==='tombstone'?e.target_id===null&&e.target_status===null:e.status==='redirect'&&idOK(e.target_id)&&e.target_id!==e.id&&['active','tombstone'].includes(e.target_status),'lifecycle_target');
   last=e.id;if(e.id===id)found=e;
  }
  check(shard.entries[0].id===chosen.first&&last===chosen.last,'lifecycle_range');return found;
 }
 async function resolve(id,signal){
  check(idOK(id),'place_id');
  // Network or integrity failure is thrown, never converted to missing.
  const active=await data.resolve(id,signal),retired=await inactive(id,signal);
  check(!(active&&retired),'lifecycle_conflict');
  if(active)return freeze({status:'active',id,record:active.record});
  if(!retired)return freeze({status:'unknown',id});
  if(retired.status==='tombstone')return freeze({status:'tombstone',id});
  const target=await data.resolve(retired.target_id,signal);
  const targetInactive=await inactive(retired.target_id,signal);
  if(retired.target_status==='tombstone'){
   check(!target&&targetInactive?.status==='tombstone','lifecycle_target');
   return freeze({status:'redirect_retired',id,target_id:retired.target_id});
  }
  check(target&&!targetInactive,'lifecycle_target');
  // Proposal only. The caller must obtain explicit approval before replacing a bookmark.
  return freeze({status:'redirect_review',id,target_id:retired.target_id,record:target.record});
 }
 return Object.freeze({index:root,resolve});
}
globalThis.AtlasLifecycleReader=Object.freeze({open});
})();
