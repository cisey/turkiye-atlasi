/* atlas-data-v1: one release-pinned reader; no synthetic or review data. */
(() => {
'use strict';
const FORMAT='atlas-data-v1', ROOT_LIMIT=100*1024, PART_LIMIT=256*1024, MAX=5000, PAGE=250;
const KINDS=['gezi','lezzet','akaryakit','sarj'], HEX=/^[a-f0-9]{64}$/, ID=/^place:[a-f0-9]{32}$/;
const check=(ok,reason)=>{if(!ok)throw Error(reason)};
function strictJSON(text,limit=256*1024){
 check(typeof text==='string'&&text.length<=limit,'json_budget');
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
const exact=(x,fields)=>object(x)&&Object.keys(x).length===fields.length&&fields.every(k=>Object.hasOwn(x,k));
const text=x=>typeof x==='string'&&x.length>0&&x.length<=512&&x===x.trim()&&!/\p{C}/u.test(x);
const date=x=>typeof x==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(x)&&Number.isFinite(Date.parse(x))&&new Date(x).toISOString().slice(0,10)===x;
const code=x=>typeof x==='string'&&/^(0[1-9]|[1-7][0-9]|8[01])$/.test(x);
const id=x=>typeof x==='string'&&ID.test(x);
const sha=x=>typeof x==='string'&&HEX.test(x);
const point=(lat,lon)=>Number.isFinite(lat)&&Number.isFinite(lon)&&lat>=35&&lat<=43&&lon>=25&&lon<=46;
function https(x){if(typeof x!=='string'||x.length>2048||/[\s\p{C}]/u.test(x))return false;try{const u=new URL(x);return u.protocol==='https:'&&!u.username&&!u.password}catch{return false}}
function freeze(x){if(object(x)||Array.isArray(x)){Object.values(x).forEach(freeze);Object.freeze(x)}return x}
const ATTRS=['brand','muzekart','charge_kw','charge_type','station_features'];
const FIELDS=['id','name','type','category','province_code','district_id','district_name','location_tier','lat','lon','access_points','attributes','links','aliases'];
function provenance(p,r){
 check(exact(p,['fields','rule_version','adapter_commit'])&&typeof p.rule_version==='string'&&/^\d+\.\d+\.\d+$/.test(p.rule_version)&&typeof p.adapter_commit==='string'&&/^[a-f0-9]{40}$/.test(p.adapter_commit),'provenance_rule');
 // Every non-null displayed field and identity/decision field needs its own lineage.
 const required=FIELDS.filter(k=>!['attributes','links','lat','lon','district_id','district_name'].includes(k));
 for(const k of ['lat','lon','district_id','district_name'])if(r[k]!==null)required.push(k);
 for(const k of Object.keys(r.attributes))if(r.attributes[k]!==null)required.push('attributes.'+k);
 for(const k of Object.keys(r.links))if(r.links[k]!==null)required.push('links.'+k);
 check(exact(p.fields,required),'provenance_coverage');
 for(const rows of Object.values(p.fields)){
  check(Array.isArray(rows)&&rows.length>=1&&rows.length<=8,'provenance_rows');
  for(const d of rows)check(exact(d,['source','source_id','revision','license','attribution','verified_on','evidence_url'])&&text(d.source)&&text(d.source_id)&&text(d.revision)&&text(d.license)&&(d.attribution===null||text(d.attribution))&&date(d.verified_on)&&https(d.evidence_url),'provenance_entry');
 }
}
function record(r,d){
 check(exact(r,[...FIELDS,'provenance'])&&id(r.id)&&text(r.name)&&r.type===d.type&&r.province_code===d.province_code&&text(r.category)&&[1,2,3].includes(r.location_tier),'record_shape');
 check((r.district_id===null&&r.district_name===null)||(text(r.district_id)&&text(r.district_name)&&!r.district_id.startsWith('demo-')),'record_district');
 check(r.location_tier===1?r.lat===null&&r.lon===null:point(r.lat,r.lon),'record_point');
 check(Array.isArray(r.access_points)&&r.access_points.length<=16&&(r.location_tier===3?r.access_points.length>0:r.access_points.length===0),'access_tier');
 const seen=new Set();
 for(const a of r.access_points){
  check(exact(a,['id','mode','role','lat','lon','evidence'])&&text(a.id)&&!seen.has(a.id)&&['walking','driving'].includes(a.mode)&&['entrance','exit','parking'].includes(a.role)&&!(a.mode==='walking'&&a.role==='parking')&&point(a.lat,a.lon)&&https(a.evidence),'access_shape');seen.add(a.id);
 }
 check(r.location_tier!==3||r.access_points.some(a=>a.role==='entrance'||a.mode==='driving'&&a.role==='parking'),'access_target');
 check(object(r.attributes)&&Object.keys(r.attributes).every(k=>ATTRS.includes(k)),'attributes');
 for(const [k,v] of Object.entries(r.attributes)){
  if(v===null)continue;
  check(k==='brand'?text(v):k==='muzekart'?typeof v==='boolean':k==='charge_kw'?Number.isFinite(v)&&v>0&&v<=100000:k==='charge_type'?['AC','DC','AC/DC'].includes(v):Array.isArray(v)&&v.length<=20&&v.every(text),'attribute_value');
 }
 check(exact(r.links,['source_url','official_url','maps_url'])&&https(r.links.source_url)&&(r.links.official_url===null||https(r.links.official_url))&&(r.links.maps_url===null||r.location_tier>=2&&https(r.links.maps_url)),'links');
 check(Array.isArray(r.aliases)&&r.aliases.length>=1&&r.aliases.length<=32,'aliases');
 const aliases=new Set();
 for(const a of r.aliases){check(exact(a,['source','source_id'])&&text(a.source)&&text(a.source_id),'alias');const key=JSON.stringify([a.source,a.source_id]);check(!aliases.has(key),'alias_duplicate');aliases.add(key)}
 provenance(r.provenance,r);
 return r;
}
async function digest(bytes){
 check(globalThis.crypto?.subtle,'crypto_unavailable');
 return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
}
async function read(root,path,limit,signal){
 const url=new URL(path,root);check(url.origin===root.origin&&url.href.startsWith(root.href),'path_scope');
 const ctrl=new AbortController(),abort=()=>ctrl.abort(signal?.reason);
 if(signal?.aborted)abort();else signal?.addEventListener('abort',abort,{once:true});
 const timer=setTimeout(()=>ctrl.abort(Error('network_timeout')),15000);
 try{
  const res=await fetch(url,{cache:'no-cache',redirect:'error',signal:ctrl.signal});
  check(res.ok,'http_'+res.status);
  const stream=res.body?.getReader();check(stream,'response_body');
  let size=0;const chunks=[];
  try{while(true){const {done,value}=await stream.read();if(done)break;size+=value.length;check(size<=limit,'file_budget');chunks.push(value)}}finally{stream.cancel().catch(()=>{})}
  if(ctrl.signal.aborted)throw ctrl.signal.reason;
  const raw=new Uint8Array(size);let offset=0;for(const chunk of chunks){raw.set(chunk,offset);offset+=chunk.length}
  return raw;
 }finally{clearTimeout(timer);signal?.removeEventListener('abort',abort)}
}
const decoder=new TextDecoder('utf-8',{fatal:true});
async function open(pin,signal){
 // Pin is compiled into the application shell, not accepted from query or data.
 check(typeof pin==='string'&&/^[a-f0-9]{64}:[a-f0-9]{64}$/.test(pin),'release_pin_required');
 const [release,manifestHash]=pin.split(':');
 const root=new URL('./data/',location.href);
 const raw=await read(root,'index.json',ROOT_LIMIT,signal);check(await digest(raw)===manifestHash,'manifest_digest');
 const manifest=strictJSON(decoder.decode(raw));
 check(exact(manifest,['format','release','generated_on','publication_approved','parts'])&&manifest.format===FORMAT&&manifest.release===release&&manifest.publication_approved===true&&date(manifest.generated_on)&&Array.isArray(manifest.parts)&&manifest.parts.length<=324,'manifest_schema');
 let total=0;const paths=new Set();
 for(const d of manifest.parts){
  check(exact(d,['province_code','type','path','sha256','count','bytes'])&&code(d.province_code)&&KINDS.includes(d.type)&&typeof d.path==='string'&&new RegExp('^iller/'+d.province_code+'/'+d.type+'/[0-9]{4}\\.json$').test(d.path)&&sha(d.sha256)&&Number.isInteger(d.count)&&d.count>0&&d.count<=PAGE&&Number.isInteger(d.bytes)&&d.bytes>0&&d.bytes<=PART_LIMIT&&!paths.has(d.path),'part_descriptor');paths.add(d.path);total+=d.count;
 }
 check(total<=MAX,'release_budget');freeze(manifest);
 const seen=new Map(),aliasOwners=new Map();
 async function part(path,signal){
  const d=manifest.parts.find(d=>d.path===path);check(d,'unknown_part');
  const raw=await read(root,'releases/'+release+'/'+d.path,d.bytes,signal);
  check(raw.length===d.bytes&&await digest(raw)===d.sha256,'part_digest');
  const doc=strictJSON(decoder.decode(raw));
  check(exact(doc,['format','release','publication_approved','province_code','type','records'])&&doc.format===FORMAT&&doc.release===release&&doc.publication_approved===true&&doc.province_code===d.province_code&&doc.type===d.type&&Array.isArray(doc.records)&&doc.records.length===d.count,'part_schema');
  const ids=new Set(),aliases=new Set();
  for(const r of doc.records){
   record(r,d);check(!ids.has(r.id)&&(!seen.has(r.id)||seen.get(r.id)===path),'duplicate_place');ids.add(r.id);
   for(const a of r.aliases){const key=JSON.stringify([a.source,a.source_id]);check(!aliases.has(key)&&(!aliasOwners.has(key)||aliasOwners.get(key)===r.id),'duplicate_alias');aliases.add(key)}
  }
  for(const r of doc.records){seen.set(r.id,path);for(const a of r.aliases)aliasOwners.set(JSON.stringify([a.source,a.source_id]),r.id)}
  return freeze(doc.records);
 }
 return Object.freeze({manifest,part});
}
function actions(r){
 const out=[{label:'Kaynak sayfası',href:r.links.source_url}];
 if(r.links.official_url)out.push({label:'Resmî sayfa',href:r.links.official_url});
 // Never trust arbitrary source-provided route URLs. Derive only a map view.
 if(r.location_tier>=2)out.push({label:'Konumu haritada gör (giriş değil)',href:'https://www.openstreetmap.org/?mlat='+r.lat+'&mlon='+r.lon+'#map=18/'+r.lat+'/'+r.lon});
 if(r.location_tier===3)for(const a of r.access_points)if(a.role==='entrance'||a.mode==='driving'&&a.role==='parking')out.push({label:(a.mode==='walking'?'Yaya girişi':a.role==='parking'?'Araç otoparkı':'Araç girişi')+' · Yol tarifi',href:'https://www.google.com/maps/dir/?api=1&destination='+encodeURIComponent(a.lat+','+a.lon)+'&travelmode='+a.mode});
 return out;
}
globalThis.AtlasReader=Object.freeze({open,actions,parseJSON:strictJSON,validateRecord:record});
})();
