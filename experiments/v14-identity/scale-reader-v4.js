/* V14C/5 isolated V4 reader; V3 data pages, V4 root/identity descriptors. */
(() => {
'use strict';
const DATA_FORMAT='atlas-synthetic-scale-v3',FORMAT='atlas-synthetic-scale-v4',ROOT_LIMIT=100*1024,PART_LIMIT=256*1024,MAX=200000,PAGE=250;
const KINDS=['gezi','lezzet','akaryakit','sarj'],HEX=/^[a-f0-9]{64}$/,ID=/^synthetic:place:[a-f0-9]{32}$/;
const lockFields=['format','synthetic','publication_approved'];
const encoder=new TextEncoder(),decoder=new TextDecoder('utf-8',{fatal:true});
const check=(ok,reason)=>{if(!ok)throw Error(reason)};
// JSON.parse silently accepts duplicate object keys, including escaped
// aliases. Validate every nested object before exposing any parsed value.
// Bound nesting; numeric coordinates need not share Python's text spelling.
function strictJSON(text){
 check(typeof text==='string'&&text.length<=256*1024,'json_budget');
 let i=0;
 const ws=()=>{while(i<text.length&&' \t\r\n'.includes(text[i]))i++};
 const string=/\"(?:[^\"\\\u0000-\u001f]|\\(?:[\"\\/bfnrt]|u[0-9a-fA-F]{4}))*\"/y;
 const primitive=/(?:true|false|null|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?)/y;
 function token(re){re.lastIndex=i;const m=re.exec(text);check(m,'json_syntax');i=re.lastIndex;return m[0]}
 function take(c){ws();check(text[i]===c,'json_syntax');i++}
 function value(depth){
  check(depth<=64,'json_depth');ws();const c=text[i];
  if(c==='{'){
   i++;ws();const keys=new Set();
   if(text[i]==='}'){i++;return}
   while(true){
    ws();const k=JSON.parse(token(string));check(!keys.has(k),'duplicate_json_key');keys.add(k);
    take(':');value(depth+1);ws();
    if(text[i]==='}'){i++;return}take(',');
   }
  }else if(c==='['){
   i++;ws();if(text[i]===']'){i++;return}
   while(true){value(depth+1);ws();if(text[i]===']'){i++;return}take(',')}
  }else if(c==='"'){token(string)}
  else{const raw=token(primitive);if(raw!=='true'&&raw!=='false'&&raw!=='null')check(Number.isFinite(Number(raw)),'json_number')}
 }
 value(0);ws();check(i===text.length,'json_syntax');
 return JSON.parse(text);
}
const object=x=>x!==null&&typeof x==='object'&&!Array.isArray(x);
const exact=(x,fields)=>object(x)&&Object.keys(x).length===fields.length&&fields.every(k=>Object.prototype.hasOwnProperty.call(x,k));
const positive=x=>Number.isInteger(x)&&x>0&&x<=MAX;
const codeOK=x=>typeof x==='string'&&/^(0[1-9]|[1-7][0-9]|8[01])$/.test(x);
const districtOK=(x,code)=>typeof x==='string'&&new RegExp('^demo-'+code+'-[1-4]$').test(x);
const idOK=x=>typeof x==='string'&&ID.test(x);
const locked=(x,format=FORMAT)=>object(x)&&x.format===format&&x.synthetic===true&&x.publication_approved===false;
const canonical=x=>Array.isArray(x)?'['+x.map(canonical).join(',')+']':object(x)?'{'+Object.keys(x).sort().map(k=>JSON.stringify(k)+':'+canonical(x[k])).join(',')+'}':JSON.stringify(x);
async function hash(bytes){
 check(globalThis.crypto?.subtle,'crypto_unavailable');
 return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
}
function descriptor(d,path,extra=[]){
 check(exact(d,['path','sha256','count',...extra])&&d.path===path&&typeof d.sha256==='string'&&HEX.test(d.sha256)&&positive(d.count),'descriptor');
}
const numbered=n=>String(n).padStart(4,'0');
function freeze(x){if(object(x)||Array.isArray(x)){for(const v of Object.values(x))freeze(v);Object.freeze(x)}return x}
const rootURL=new URL('./scale-v4-data/',location.href);
async function read(path,limit,signal){
 const url=new URL(path,rootURL);
 check(url.origin===rootURL.origin&&url.href.startsWith(rootURL.href),'path_scope');
 const controller=new AbortController();
 const abort=()=>controller.abort(signal?.reason);
 if(signal?.aborted)abort();else signal?.addEventListener('abort',abort,{once:true});
 const timer=setTimeout(()=>controller.abort(Error('network_timeout')),15000);
 try{
  if(controller.signal.aborted)throw controller.signal.reason;
  const response=await fetch(url,{cache:'no-cache',redirect:'error',signal:controller.signal});
  check(response.ok,'http_'+response.status);
  const reader=response.body?.getReader();check(reader,'response_body');
  const chunks=[];let size=0;
  try{while(true){const {done,value}=await reader.read();if(done)break;size+=value.length;check(size<=limit,'file_budget');chunks.push(value)}}finally{reader.cancel().catch(()=>{})}
  if(controller.signal.aborted)throw controller.signal.reason;
  const bytes=new Uint8Array(size);let offset=0;
  for(const chunk of chunks){bytes.set(chunk,offset);offset+=chunk.length}
  return bytes;
 }catch(e){if(controller.signal.aborted)throw controller.signal.reason;throw e}
 finally{clearTimeout(timer);signal?.removeEventListener('abort',abort)}
}
// expectedRelease must come from an independently trusted application shell,
// not the downloaded index. Without a pin this is integrity-only preview.
async function open(signal,{expectedRelease}={}){
 check(expectedRelease===undefined||(typeof expectedRelease==='string'&&HEX.test(expectedRelease)),'root_pin_invalid');
 const x=strictJSON(decoder.decode(await read('index.json',ROOT_LIMIT,signal)));
 check(locked(x)&&exact(x,[...lockFields,'published_records','count','provinces','identity','release'])&&x.published_records===0&&Number.isInteger(x.count)&&x.count>=0&&x.count<=MAX&&typeof x.release==='string'&&HEX.test(x.release)&&object(x.provinces)&&object(x.identity),'root_schema');
 let count=0,ids=0;
 for(const [code,d] of Object.entries(x.provinces)){check(codeOK(code),'province_code');descriptor(d,'provinces/'+code+'.json');count+=d.count}
 for(const [prefix,d] of Object.entries(x.identity)){check(/^[a-f0-9]{2}$/.test(prefix),'bucket_name');descriptor(d,'identity/'+prefix+'/index.json');ids+=d.count}
 check(count===x.count&&ids===count,'root_count');
 const copy={...x};delete copy.release;
 check(await hash(encoder.encode(canonical(copy)+'\n'))===x.release,'root_digest');
 check(expectedRelease===undefined||x.release===expectedRelease,'root_pin_mismatch');
 const index=freeze(x);
 async function part(d,signal,format=FORMAT){
  const bytes=await read('releases/'+index.release+'/'+d.path,PART_LIMIT,signal);
  check(await hash(bytes)===d.sha256,'part_digest');
  const doc=strictJSON(decoder.decode(bytes));check(locked(doc,format),'part_lock');return doc;
 }
 async function province(code,signal){
  check(codeOK(code),'province_code');
  const d=index.provinces[code];if(!d)return null;
  const x=await part(d,signal,DATA_FORMAT);
  check(exact(x,[...lockFields,'province','groups'])&&x.province===code&&Array.isArray(x.groups),'province_schema');
  let total=0;const seen=new Set();
  for(const g of x.groups){
   check(exact(g,['kind','district','count','pages'])&&KINDS.includes(g.kind)&&districtOK(g.district,code)&&positive(g.count)&&Array.isArray(g.pages)&&g.pages.length>0,'group_schema');
   const key=g.kind+':'+g.district;check(!seen.has(key),'group_duplicate');seen.add(key);
   let count=0;
   g.pages.forEach((d,n)=>{descriptor(d,'data/'+code+'/'+g.kind+'/'+g.district+'/'+numbered(n)+'.json');check(d.count<=PAGE,'page_count');count+=d.count});
   check(count===g.count,'group_count');total+=count;
  }
  check(total===d.count,'province_count');return freeze(x);
 }
 async function pageFrom(directory,kind,district,n,signal){
  check(KINDS.includes(kind)&&Number.isInteger(n)&&n>=0,'selection');
  if(!directory)return null;
  const code=directory.province;check(districtOK(district,code),'district');
  const g=directory.groups.find(g=>g.kind===kind&&g.district===district),d=g?.pages[n];
  if(!d)return null;
  const records=await dataPage(d,code,kind,district,signal);
  return freeze({release:index.release,page:n,offset:g.pages.slice(0,n).reduce((sum,p)=>sum+p.count,0),pages:g.pages.length,count:g.count,records});
 }
 async function dataPage(d,code,kind,district,signal){
  const x=await part(d,signal,DATA_FORMAT);
  check(exact(x,[...lockFields,'province','kind','district','records'])&&x.province===code&&x.kind===kind&&x.district===district&&Array.isArray(x.records)&&x.records.length===d.count,'page_schema');
  let previous='';
  for(const r of x.records){
   check(exact(r,['id','province_code','type','district_id','name','lat','lon','synthetic','publication_approved'])&&idOK(r.id)&&r.id>previous&&r.province_code===code&&r.type===kind&&r.district_id===district&&typeof r.name==='string'&&r.name.startsWith('Sentetik ')&&[...r.name].length<=512&&r.name===r.name.trim()&&!/\p{C}/u.test(r.name)&&Number.isFinite(r.lat)&&r.lat>=35&&r.lat<=43&&Number.isFinite(r.lon)&&r.lon>=25&&r.lon<=46&&r.synthetic===true&&r.publication_approved===false,'record_schema');previous=r.id;
  }
  return freeze(x.records);
 }
 // Cache only verified, immutable province directories in this release.
 // Bound memory by both entry count and the raw per-part limit (8 x 256 KiB).
 const cache=new Map(),pending=new Map(),CACHE_LIMIT=8;
 function remember(code,directory){
  if(!directory)return directory;
  cache.delete(code);cache.set(code,directory);
  if(cache.size>CACHE_LIMIT)cache.delete(cache.keys().next().value);
  return directory;
 }
 function waitFor(task,signal){
  if(!signal)return task;
  if(signal.aborted)return Promise.reject(signal.reason);
  return new Promise((resolve,reject)=>{
   const abort=()=>{signal.removeEventListener('abort',abort);reject(signal.reason)};
   signal.addEventListener('abort',abort,{once:true});
   task.then(v=>{signal.removeEventListener('abort',abort);resolve(v)},e=>{signal.removeEventListener('abort',abort);reject(e)});
  });
 }
 async function getProvince(code,signal){
  check(codeOK(code),'province_code');
  if(signal?.aborted)throw signal.reason;
  if(cache.has(code))return remember(code,cache.get(code));
  let task=pending.get(code);
  if(!task){
   // Shared requests have their own 15-second deadline; cancelling one
   // waiter cannot cancel another waiter or poison the cache.
   task=province(code).then(x=>remember(code,x)).finally(()=>pending.delete(code));
   pending.set(code,task);
  }
  return waitFor(task,signal);
 }
 async function page(code,kind,district,n=0,signal){
  return pageFrom(await getProvince(code,signal),kind,district,n,signal);
 }
 async function resolve(id,signal){
  check(idOK(id),'place_id');
  const prefix=(await hash(encoder.encode(id))).slice(0,2),d=index.identity[prefix];if(!d)return null;
  const dir=await part(d,signal);
  check(exact(dir,[...lockFields,'bucket','parts'])&&dir.bucket===prefix&&Array.isArray(dir.parts),'bucket_schema');
  let total=0,previous='';let chosen=null;
  dir.parts.forEach((p,n)=>{
   descriptor(p,'identity/'+prefix+'/'+numbered(n)+'.json',['first','last']);
   check(p.count<=PAGE&&idOK(p.first)&&idOK(p.last)&&p.first<=p.last&&p.first>previous,'identity_range');
   previous=p.last;total+=p.count;if(p.first<=id&&id<=p.last)chosen=p;
  });
  check(total===d.count,'bucket_count');if(!chosen)return null;
  const shard=await part(chosen,signal);
  check(exact(shard,[...lockFields,'bucket','entries'])&&shard.bucket===prefix&&Array.isArray(shard.entries)&&shard.entries.length===chosen.count,'identity_part');
  previous='';let found=null;
  for(const e of shard.entries){
   check(exact(e,['id','province','kind','district','page','page_sha256','page_count'])&&typeof e.page_sha256==='string'&&HEX.test(e.page_sha256)&&positive(e.page_count)&&e.page_count<=PAGE&&idOK(e.id)&&e.id>previous&&codeOK(e.province)&&KINDS.includes(e.kind)&&districtOK(e.district,e.province)&&typeof e.page==='string'&&new RegExp('^data/'+e.province+'/'+e.kind+'/'+e.district+'/[0-9]{4}\\.json$').test(e.page),'identity_entry');
   check((await hash(encoder.encode(e.id))).slice(0,2)===prefix,'identity_bucket');previous=e.id;if(e.id===id)found=e;
  }
  check(shard.entries[0].id===chosen.first&&previous===chosen.last,'identity_range');if(!found)return null;
  // The province tree is authoritative in every cache state. The V4
  // descriptor is a redundant assertion, not permission to bypass it.
  const directory=await getProvince(found.province,signal);
  const group=directory?.groups.find(g=>g.kind===found.kind&&g.district===found.district);
  const pageDescriptor=group?.pages.find(p=>p.path===found.page);
  check(pageDescriptor&&pageDescriptor.sha256===found.page_sha256&&pageDescriptor.count===found.page_count,'identity_descriptor_mismatch');
  const target=pageDescriptor;
  const rows=await dataPage(target,found.province,found.kind,found.district,signal);
  const row=rows.find(r=>r.id===id);check(row,'identity_target');
  return freeze({release:index.release,record:row});
 }
 return Object.freeze({index,province:getProvince,page,resolve});
}
globalThis.AtlasScaleReaderV4=Object.freeze({open,parseJSON:strictJSON});
})();
