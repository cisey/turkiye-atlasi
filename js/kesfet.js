/* Synthetic preview only. No network calls to original Atlas repositories. */
(() => {
'use strict';
const FORMAT='atlas-synthetic-preview-v1', KINDS=['gezi','lezzet','akaryakit','sarj'], LABELS={gezi:'Gezi',lezzet:'Lezzet',akaryakit:'Akaryakıt',sarj:'Şarj'}, PROVINCES={'41':'Kocaeli','54':'Sakarya'};
const HEX=/^[a-f0-9]{64}$/, ID=/^synthetic:(gezi|lezzet|akaryakit|sarj):[a-f0-9]{24}$/;
function check(ok,code){if(!ok)throw Error(code)}
function object(x){return x!==null&&typeof x==='object'&&!Array.isArray(x)}
function keys(x,list){return object(x)&&Object.keys(x).sort().join('|')===list.slice().sort().join('|')}
function locked(x){return object(x)&&x.format===FORMAT&&x.synthetic===true&&x.publication_approved===false}
function canonical(x){if(Array.isArray(x))return '['+x.map(canonical).join(',')+']';if(object(x))return '{'+Object.keys(x).sort().map(k=>JSON.stringify(k)+':'+canonical(x[k])).join(',')+'}';return JSON.stringify(x)}
async function hash(bytes){check(globalThis.crypto?.subtle,'crypto_unavailable');const result=await crypto.subtle.digest('SHA-256',bytes);return Array.from(new Uint8Array(result),b=>b.toString(16).padStart(2,'0')).join('')}
const encoder=new TextEncoder(),decoder=new TextDecoder('utf-8',{fatal:true});
function parse(bytes){return JSON.parse(decoder.decode(bytes))}
async function validateIndex(x){
 check(locked(x)&&keys(x,['format','synthetic','publication_approved','published_records','count','provinces','versions','release'])&&x.published_records===0&&HEX.test(x.release),'index_schema');
 check(Number.isInteger(x.count)&&x.count>=0&&x.count<=20000&&Array.isArray(x.provinces)&&x.provinces.length===2,'index_count');
 const codes=new Set();let total=0;
 for(const p of x.provinces){
  check(keys(p,['code','name','categories'])&&Object.hasOwn(PROVINCES,p.code)&&p.name===PROVINCES[p.code]&&!codes.has(p.code),'province_schema');codes.add(p.code);
  check(Array.isArray(p.categories)&&p.categories.length===4,'categories_schema');const types=new Set();
  for(const c of p.categories){
   check(keys(c,['type','count','path','sha256'])&&KINDS.includes(c.type)&&!types.has(c.type)&&Number.isInteger(c.count)&&c.count>=0&&c.count<=20000,'category_schema');types.add(c.type);
   check(c.count===0?c.path===null&&c.sha256===null:c.path==='iller/'+p.code+'/'+c.type+'.json'&&typeof c.sha256==='string'&&HEX.test(c.sha256),'category_path');total+=c.count;
  }
 }
 check(total===x.count&&keys(x.versions,['path','sha256'])&&x.versions.path==='veri-surumleri.json'&&HEX.test(x.versions.sha256),'index_total');
 const copy={...x};delete copy.release;
 check(await hash(encoder.encode(canonical(copy)+'\n'))===x.release,'index_digest');
 return x;
}
function textOrNull(v){return v===null||typeof v==='string'&&v.length>0&&v.length<=512}
function validatePackage(x,code,kind,count){
 check(locked(x)&&keys(x,['format','province','type','synthetic','publication_approved','records'])&&x.province===code&&x.type===kind&&Array.isArray(x.records)&&x.records.length===count,'package_schema');
 const seen=new Set(),required=['id','name','province_code','district_id','district_name','lat','lon','type','category','synthetic','publication_approved'],allowed=new Set([...required,'brand','muzekart','donem','charge_kw','charge_type']);
 for(const r of x.records){
  check(object(r)&&required.every(k=>Object.hasOwn(r,k))&&Object.keys(r).every(k=>allowed.has(k))&&r.synthetic===true&&r.publication_approved===false&&typeof r.id==='string'&&ID.test(r.id)&&r.id.startsWith('synthetic:'+kind+':')&&!seen.has(r.id),'record_identity');
  seen.add(r.id);
  check(r.province_code===code&&r.type===kind&&typeof r.name==='string'&&r.name.startsWith('Sentetik ')&&r.name.length<=512&&textOrNull(r.category),'record_scope');
  check(Number.isFinite(r.lat)&&r.lat>=35&&r.lat<=43&&Number.isFinite(r.lon)&&r.lon>=25&&r.lon<=46,'record_coordinate');
  check((r.district_id===null&&r.district_name===null)||(typeof r.district_id==='string'&&r.district_id.startsWith('demo-')&&typeof r.district_name==='string'&&r.district_name.length>0&&r.district_name.length<=512),'record_district');
  for(const k of ['brand','donem'])if(Object.hasOwn(r,k))check(textOrNull(r[k]),'record_attribute');
  if(Object.hasOwn(r,'muzekart'))check(r.muzekart===null||typeof r.muzekart==='boolean','record_attribute');
  if(Object.hasOwn(r,'charge_kw'))check(r.charge_kw===null||Number.isFinite(r.charge_kw)&&r.charge_kw>0&&r.charge_kw<=100000,'record_attribute');
  if(Object.hasOwn(r,'charge_type'))check([null,'AC','DC','AC/DC'].includes(r.charge_type),'record_attribute');
 }
 return x.records;
}
async function read(path,max){
 // Embedded standalone demo uses the exact same bytes as HTTP packages.
 if(globalThis.ATLAS_PREVIEW_BYTES){
  const value=globalThis.ATLAS_PREVIEW_BYTES[path];check(typeof value==='string','missing_file');
  const bytes=encoder.encode(value);check(bytes.length<=max,'file_size');return bytes;
 }
 const url=new URL('./preview-data/'+path,location.href);
 const response=await fetch(url,{cache:'no-cache',redirect:'error'});
 check(response.ok,'http_'+response.status);
 const reader=response.body?.getReader();check(reader,'response_body');
 let length=0;const chunks=[];
 try{while(true){const {done,value}=await reader.read();if(done)break;length+=value.length;check(length<=max,'file_size');chunks.push(value)}}finally{await reader.cancel().catch(()=>{});}
 const bytes=new Uint8Array(length);let offset=0;for(const chunk of chunks){bytes.set(chunk,offset);offset+=chunk.length}return bytes;
}
const $=id=>document.getElementById(id);
const province=$('explore-province'),kind=$('explore-kind'),district=$('explore-district'),query=$('explore-query'),cards=$('explore-cards'),state=$('explore-state'),summary=$('explore-summary'),retry=$('explore-retry'),tabs=$('explore-tabs');
let index=null,records=[],generation=0,ready=false;
function el(tag,content,cls){const node=document.createElement(tag);if(content!==undefined)node.textContent=content;if(cls)node.className=cls;return node}
function option(value,label){const node=el('option',label);node.value=value;return node}
function message(text,error=false){state.textContent=text;state.dataset.error=String(error);retry.hidden=!error}
function districtOptions(){district.replaceChildren(option('','Tüm ilçeler'));const d=new Map();for(const r of records)d.set(r.district_id??'unknown',r.district_name??'İlçesi bilinmiyor');for(const [id,name] of [...d].sort((a,b)=>a[1].localeCompare(b[1],'tr')))district.append(option(id,name))}
function render(){
 if(!ready)return;
 const needle=query.value.toLocaleLowerCase('tr').trim();
 const visible=records.filter(r=>(!district.value||(r.district_id??'unknown')===district.value)&&[r.name,r.category,r.brand,r.district_name].filter(Boolean).join(' ').toLocaleLowerCase('tr').includes(needle));
 cards.replaceChildren();summary.textContent=visible.length+' / '+records.length+' kayıt';
 for(const r of visible){
  const article=el('article',undefined,'explore-card');article.append(el('small',LABELS[r.type]+' · '+PROVINCES[r.province_code]+' · '+(r.district_name??'İlçe bilinmiyor'),'explore-meta'),el('h2',r.name));
  const info=[r.category,r.brand,r.muzekart===true?'Müzekart (örnek)':null,r.donem,r.charge_kw!=null?r.charge_kw+' kW':null,r.charge_type].filter(Boolean);
  if(info.length)article.append(el('p',info.join(' · ')));
  article.append(el('small','Sentetik kayıt · Gerçek konum / yol tarifi değildir','explore-meta'));cards.append(article);
 }
 message(visible.length?'':records.length?'Aramana uyan kayıt yok.':'Bu il ve kategoride örnek veri yok. Diğer kategorileri seçebilirsin.');
}
function updateTabs(){for(const b of tabs.querySelectorAll('button')){const c=index?.provinces.find(p=>p.code===province.value)?.categories.find(c=>c.type===b.dataset.kind);b.setAttribute('aria-pressed',String(kind.value===b.dataset.kind));b.textContent=LABELS[b.dataset.kind]+(c?' · '+c.count:'')}}
async function select(){
 const ticket=++generation;ready=false;records=[];cards.replaceChildren();summary.textContent='';districtOptions();updateTabs();message('Veri yükleniyor…');
 try{
  const p=index.provinces.find(p=>p.code===province.value),c=p?.categories.find(c=>c.type===kind.value);check(c,'selection');
  let rows=[];
  if(c.count){const bytes=await read('releases/'+index.release+'/'+c.path,2*1024*1024);check(await hash(bytes)===c.sha256,'package_digest');rows=validatePackage(parse(bytes),p.code,c.type,c.count)}
  if(ticket!==generation)return;
  records=rows;ready=true;districtOptions();render();
 }catch(e){if(ticket!==generation)return;message('Veri doğrulanamadı. Kayıt gösterilmiyor. ('+e.message+')',true)}
}
async function boot(){
 const ticket=++generation;index=null;ready=false;cards.replaceChildren();records=[];summary.textContent='';districtOptions();province.disabled=kind.disabled=district.disabled=query.disabled=true;for(const b of tabs.querySelectorAll('button'))b.disabled=true;message('Veri dizini yükleniyor…');
 try{
  const x=await validateIndex(parse(await read('index.json',128*1024)));if(ticket!==generation)return;index=x;
  province.replaceChildren(...x.provinces.map(p=>option(p.code,p.name)));kind.replaceChildren(...KINDS.map(k=>option(k,LABELS[k])));
  const params=new URLSearchParams(location.search);if(Object.hasOwn(PROVINCES,params.get('il')))province.value=params.get('il');if(KINDS.includes(params.get('tur')))kind.value=params.get('tur');
  province.disabled=kind.disabled=district.disabled=query.disabled=false;for(const b of tabs.querySelectorAll('button'))b.disabled=false;select();
 }catch(e){if(ticket!==generation)return;message('Örnek veri dizini açılamadı. ('+e.message+')',true)}
}
for(const k of KINDS){const b=el('button',LABELS[k]);b.type='button';b.dataset.kind=k;b.addEventListener('click',()=>{kind.value=k;select()});tabs.append(b)}
province.addEventListener('change',select);kind.addEventListener('change',select);district.addEventListener('change',render);query.addEventListener('input',render);retry.addEventListener('click',()=>index?select():boot());boot();
})();
