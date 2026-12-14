/* Isolated synthetic copy experiment. No legacy or bundle writes. */
(() => {
'use strict';
const OLD=['turkiye-atlasi:synthetic-favorites:v1','turkiye-atlasi:synthetic-favorites:v2'];
const KEY='turkiye-atlasi:synthetic-bridge-favorites:v1',FORMAT='atlas-synthetic-bridge-favorites-v1';
const $=id=>document.getElementById(id),check=(x,c)=>{if(!x)throw Error(c)};
const exact=(x,ks)=>x!==null&&typeof x==='object'&&!Array.isArray(x)&&Object.keys(x).length===ks.length&&ks.every(k=>Object.hasOwn(x,k));
const hex=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x);
const stable=x=>typeof x==='string'&&/^synthetic:place:[a-f0-9]{32}$/.test(x);
const kinds=['gezi','lezzet','akaryakit','sarj'];
const oldFields=['id','type','province_code','name','district_name','release'];
const targetFields=['id','type','province_code','name','district_id','lat','lon','release'];
const validName=x=>typeof x==='string'&&x.startsWith('Sentetik ')&&x.length<=512&&!/[\u0000-\u001f\u007f]/u.test(x);
const same=(a,b,fields)=>fields.every(k=>a[k]===b[k]);
const oldValid=(x,v)=>exact(x,oldFields)&&kinds.includes(x.type)&&['41','54'].includes(x.province_code)&&validName(x.name)&&
 (x.district_name===null||typeof x.district_name==='string'&&x.district_name.length<=512)&&hex(x.release)&&
 (v===2?stable(x.id):typeof x.id==='string'&&new RegExp('^synthetic:'+x.type+':[a-f0-9]{24}$').test(x.id));
const targetValid=x=>exact(x,targetFields)&&stable(x.id)&&kinds.includes(x.type)&&['41','54'].includes(x.province_code)&&validName(x.name)&&
 typeof x.district_id==='string'&&new RegExp('^demo-'+x.province_code+'-[1-4]$').test(x.district_id)&&Number.isFinite(x.lat)&&x.lat>=35&&x.lat<=43&&Number.isFinite(x.lon)&&x.lon>=25&&x.lon<=46&&hex(x.release);
const snap=(r,release)=>Object.fromEntries(targetFields.map(k=>[k,k==='release'?release:r[k]]));
function readList(raw,format,valid){
 if(raw===null)return [];
 check(raw.length<=256*1024,'storage_budget');
 const x=AtlasScaleReader.parseJSON(raw);
 check(exact(x,['format','items'])&&x.format===format&&Array.isArray(x.items)&&x.items.length<=500,'storage_schema');
 const ids=new Set();for(const item of x.items){check(valid(item)&&!ids.has(item.id),'storage_item');ids.add(item.id)}
 return x.items;
}
const raws=()=>[...OLD,KEY].map(k=>localStorage.getItem(k));
const unchanged=r=>raws().every((x,i)=>x===r[i]);
let epoch=0,proposal=null,busy=false;
function state(s,t){$('status').dataset.state=s;$('status').textContent=t}
function clear(){epoch++;proposal=null;$('review').replaceChildren();$('confirm').hidden=$('cancel').hidden=true}
function disable(b){busy=b;$('v1').disabled=$('v2').disabled=$('confirm').disabled=b}
async function mapping(){
 const pins=globalThis.BRIDGE_PINS;check(pins&&hex(pins.mappingHash)&&hex(pins.targetRelease),'pins');
 const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),15000);
 let bytes;
 try{
  const r=await fetch('./bridge.json',{cache:'no-store',redirect:'error',signal:controller.signal});check(r.ok,'mapping_http');
  const stream=r.body?.getReader();check(stream,'mapping_body');
  let n=0,chunks=[];
  try{while(true){const {done,value}=await stream.read();if(done)break;n+=value.length;check(n<=32768,'mapping_budget');chunks.push(value)}}finally{stream.cancel().catch(()=>{})}
  bytes=new Uint8Array(n);let offset=0;for(const c of chunks){bytes.set(c,offset);offset+=c.length}
 }finally{clearTimeout(timer)}
 const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
 check(hash===pins.mappingHash,'mapping_pin');
 const doc=AtlasScaleReader.parseJSON(new TextDecoder('utf-8',{fatal:true}).decode(bytes));
 check(exact(doc,['format','synthetic','publication_approved','ledger_blob','v1_release','v2_release','target_release','entries','coverage'])&&typeof doc.ledger_blob==='string'&&/^[a-f0-9]{40}$/.test(doc.ledger_blob)&&doc.format==='atlas-synthetic-favorite-bridge-v1'&&doc.synthetic===true&&doc.publication_approved===false&&doc.target_release===pins.targetRelease&&hex(doc.v1_release)&&hex(doc.v2_release)&&Array.isArray(doc.entries)&&doc.entries.length===6,'mapping_schema');
 const reader=await AtlasScaleReader.open(undefined,{expectedRelease:pins.targetRelease});
 const v1=new Set(),v2=new Set(),projected=[],unresolved=[],verified=new Map();
 for(const e of doc.entries){
  check(exact(e,['v1','v2','target_id','old_lat','old_lon'])&&Number.isFinite(e.old_lat)&&e.old_lat>=35&&e.old_lat<=43&&Number.isFinite(e.old_lon)&&e.old_lon>=25&&e.old_lon<=46&&oldValid(e.v1,1)&&oldValid(e.v2,2)&&e.v1.release===doc.v1_release&&e.v2.release===doc.v2_release&&!v1.has(e.v1.id)&&!v2.has(e.v2.id)&&same(e.v1,e.v2,['type','province_code','name','district_name']),'mapping_entry');
  v1.add(e.v1.id);v2.add(e.v2.id);
  if(e.target_id===null){check(await reader.resolve(e.v2.id)===null,'unresolved_in_projection');unresolved.push(e.v2.id)}
  else{
   check(e.target_id===e.v2.id,'mapping_identity');
   const hit=await reader.resolve(e.target_id);check(hit&&hit.release===doc.target_release,'target_missing');
   const t=snap(hit.record,hit.release);
   check(targetValid(t)&&t.id===e.v2.id&&same(t,e.v2,['type','province_code','name'])&&t.lat===e.old_lat&&t.lon===e.old_lon,'target_snapshot');
   projected.push(e.target_id);verified.set(t.id,t);
  }
 }
 check(exact(doc.coverage,['active_projected','active_unresolved'])&&JSON.stringify(projected.sort())===JSON.stringify(doc.coverage.active_projected)&&JSON.stringify(unresolved.sort())===JSON.stringify(doc.coverage.active_unresolved)&&reader.index.count===projected.length,'mapping_coverage');
 return {doc,verified};
}
async function prepare(version,raw){
 const key='v'+version;
 const items=readList(raw[version-1],'atlas-synthetic-favorites-v'+version,x=>oldValid(x,version));
 const targets=readList(raw[2],FORMAT,targetValid);
 const {doc,verified}=await mapping(),entries=new Map(doc.entries.map(e=>[e[key].id,e]));
 // Every previously copied item must belong to the same pinned projection.
 for(const t of targets){const expected=verified.get(t.id);check(expected&&same(expected,t,targetFields),'target_conflict')}
 const byID=new Map(targets.map(t=>[t.id,t])),adds=[],lines=[];
 for(const item of items){
  const e=entries.get(item.id);
  if(!e||!same(item,e[key],oldFields)){lines.push({name:item.name,reason:'Eski kayıt/sürüm doğrulanamadı; korunuyor.'});continue}
  if(e.target_id===null){lines.push({name:item.name,reason:'Aktif kimlik korunuyor; ilçe belirsiz, kopyalanmayacak.'});continue}
  const t=verified.get(e.target_id);check(t,'target_missing');
  const existing=byID.get(t.id);
  if(existing){check(same(existing,t,targetFields),'target_conflict');lines.push({name:item.name,reason:'Aynı doğrulanmış hedef zaten var.'});continue}
  byID.set(t.id,t);adds.push(t);lines.push({name:item.name,reason:'Kopyalama önerisi · '+t.lat+', '+t.lon+' · '+t.district_id});
 }
 check(targets.length+adds.length<=500,'target_limit');
 const next=JSON.stringify({format:FORMAT,items:[...targets,...adds]});check(next.length<=256*1024,'storage_budget');
 return {adds,lines,next};
}
async function inspect(version){
 if(busy)return;clear();const ticket=epoch;disable(true);state('loading','Doğrulanıyor…');
 try{
  const raw=raws(),p=await prepare(version,raw);
  check(ticket===epoch&&unchanged(raw),'storage_conflict');
  for(const l of p.lines){const a=document.createElement('article'),h=document.createElement('strong'),t=document.createElement('p');h.textContent=l.name;t.textContent=l.reason;a.append(h,t);$('review').append(a)}
  proposal={version,raw,ticket,next:p.next};$('confirm').hidden=!p.adds.length;$('cancel').hidden=false;
  state('review',p.adds.length+' doğrulanmış öneri; eski listeler korunuyor.');
 }catch(e){if(ticket===epoch){clear();state('error','İnceleme başarısız; hiçbir liste değiştirilmedi.')}}finally{disable(false)}
}
$('v1').onclick=()=>inspect(1);$('v2').onclick=()=>inspect(2);
$('cancel').onclick=()=>{clear();state('cancelled','Vazgeçildi; listeler değişmedi.')};
$('confirm').onclick=async()=>{
 if(busy||!proposal)return;
 const p=proposal;disable(true);
 try{
  check(navigator.locks?.request,'lock_unavailable');
  // Revalidate bytes before locking; CAS and ticket checked again inside locks.
  const fresh=await prepare(p.version,p.raw);
  check(fresh.adds.length&&fresh.next===p.next,'proposal_changed');
  // Never queue behind another tab indefinitely: refuse if any lock is busy.
  const locked=(key,fn)=>navigator.locks.request(key,{mode:'exclusive',ifAvailable:true},lock=>{
   check(lock,'lock_busy');return fn();
  });
  await locked(OLD[0],()=>locked(OLD[1],()=>locked(KEY,()=>{
   check(p.ticket===epoch&&proposal===p&&unchanged(p.raw),'storage_conflict');
   localStorage.setItem(KEY,p.next);
  })));
  clear();state('saved','Onaylanan öneriler ayrı deneme listesine kopyalandı.');
 }catch(e){if(p.ticket===epoch){clear();state('error','Kopyalanmadı; eski listeler korunuyor.')}}finally{disable(false)}
};
window.addEventListener('storage',e=>{if(e.key===null||[...OLD,KEY].includes(e.key)){clear();state('conflict','Başka sekmede liste değişti; yeniden incele.')}});
})();
