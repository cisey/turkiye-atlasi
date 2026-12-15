/* Synthetic preview only. No network calls to original Atlas repositories. */
(() => {
'use strict';
if(document.querySelector('meta[name="atlas-data-pin"]'))return;
const FORMAT='atlas-synthetic-preview-v1', KINDS=['gezi','lezzet','akaryakit','sarj'], LABELS={gezi:'Gezi',lezzet:'Lezzet',akaryakit:'Akaryakıt',sarj:'Şarj'}, PROVINCES={'41':'Kocaeli','54':'Sakarya'};
const V2='atlas-synthetic-preview-v2', LEGACY_RELEASE='d616a9badab8857c09d555dfbe273c6de5e8e2d7eb684c6c1adaf7d4e771d61e';
const HEX=/^[a-f0-9]{64}$/, LEGACY=/^synthetic:(gezi|lezzet|akaryakit|sarj):[a-f0-9]{24}$/, STABLE=/^synthetic:place:[a-f0-9]{32}$/, ID=/^synthetic:(?:(?:gezi|lezzet|akaryakit|sarj):[a-f0-9]{24}|place:[a-f0-9]{32})$/;
const validId=(id,kind,format)=>typeof id==='string'&&(format===V2?STABLE.test(id):LEGACY.test(id)&&id.startsWith('synthetic:'+kind+':'));
function check(ok,code){if(!ok)throw Error(code)}
function object(x){return x!==null&&typeof x==='object'&&!Array.isArray(x)}
function keys(x,list){return object(x)&&Object.keys(x).length===list.length&&list.every(k=>Object.hasOwn(x,k))}
function locked(x){return object(x)&&[FORMAT,V2].includes(x.format)&&x.synthetic===true&&x.publication_approved===false}
function canonical(x){if(Array.isArray(x))return '['+x.map(canonical).join(',')+']';if(object(x))return '{'+Object.keys(x).sort().map(k=>JSON.stringify(k)+':'+canonical(x[k])).join(',')+'}';return JSON.stringify(x)}
// Self-contained preview only: some Android file viewers have no secure WebCrypto context.
function offlineHash(bytes){
 const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
 const H=new Uint32Array([0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19]);
 check(bytes.length<=2*1024*1024,'file_size');
 const padded=new Uint8Array(Math.ceil((bytes.length+9)/64)*64);padded.set(bytes);padded[bytes.length]=128;
 const view=new DataView(padded.buffer);view.setUint32(padded.length-4,bytes.length*8);
 const W=new Uint32Array(64),ror=(v,n)=>(v>>>n)|(v<<(32-n));
 for(let pos=0;pos<padded.length;pos+=64){
  for(let i=0;i<16;i++)W[i]=view.getUint32(pos+4*i);
  for(let i=16;i<64;i++){const x=W[i-15],y=W[i-2];W[i]=(W[i-16]+(ror(x,7)^ror(x,18)^(x>>>3))+W[i-7]+(ror(y,17)^ror(y,19)^(y>>>10)))>>>0}
  let [a,b,c,d,e,f,g,h]=H;
  for(let i=0;i<64;i++){const t1=(h+(ror(e,6)^ror(e,11)^ror(e,25))+((e&f)^(~e&g))+K[i]+W[i])>>>0,t2=((ror(a,2)^ror(a,13)^ror(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0}
  [a,b,c,d,e,f,g,h].forEach((v,i)=>H[i]=(H[i]+v)>>>0)
 }
 return Array.from(H,v=>v.toString(16).padStart(8,'0')).join('');
}
async function hash(bytes){
 if(globalThis.crypto?.subtle){const result=await crypto.subtle.digest('SHA-256',bytes);return Array.from(new Uint8Array(result),b=>b.toString(16).padStart(2,'0')).join('')}
 check(globalThis.ATLAS_PREVIEW_BYTES,'crypto_unavailable');
 return offlineHash(bytes);
}
const encoder=new TextEncoder(),decoder=new TextDecoder('utf-8',{fatal:true});
function parse(bytes){return JSON.parse(decoder.decode(bytes))}
async function validateIndex(x){
 check(locked(x)&&((x.format===V2)===(document.documentElement.dataset.identityVersion==='2'))&&keys(x,['format','synthetic','publication_approved','published_records','count','provinces','versions','release','quarantine',...(x.format===V2?['migration']:[])])&&x.published_records===0&&HEX.test(x.release),'index_schema');
 check(Number.isInteger(x.count)&&x.count>=0&&x.count<=20000&&Array.isArray(x.provinces)&&x.provinces.length===2,'index_count');
 if(x.format===V2)check(keys(x.migration,['path','sha256','from_release'])&&x.migration.path==='identity-migration.json'&&HEX.test(x.migration.sha256)&&x.migration.from_release===LEGACY_RELEASE,'migration_schema');
 const codes=new Set(),ids=new Set();let total=0;
 check(keys(x.quarantine,['groups','rows'])&&Number.isInteger(x.quarantine.groups)&&Number.isInteger(x.quarantine.rows)&&x.quarantine.groups>=0&&x.quarantine.rows>=2*x.quarantine.groups&&x.quarantine.rows<=20000,'quarantine_schema');
 for(const p of x.provinces){
  check(keys(p,['code','name','categories'])&&Object.hasOwn(PROVINCES,p.code)&&p.name===PROVINCES[p.code]&&!codes.has(p.code),'province_schema');codes.add(p.code);
  check(Array.isArray(p.categories)&&p.categories.length===4,'categories_schema');const types=new Set();
  for(const c of p.categories){
   check(keys(c,['type','count','path','sha256','ids'])&&KINDS.includes(c.type)&&!types.has(c.type)&&Number.isInteger(c.count)&&c.count>=0&&c.count<=20000,'category_schema');types.add(c.type);
   check(c.count===0?c.path===null&&c.sha256===null:c.path==='iller/'+p.code+'/'+c.type+'.json'&&typeof c.sha256==='string'&&HEX.test(c.sha256),'category_path');total+=c.count;
   check(Array.isArray(c.ids)&&c.ids.length===c.count,'identity_directory');
   for(const id of c.ids){check(validId(id,c.type,x.format)&&!ids.has(id),'global_duplicate');ids.add(id)}
  }
 }
 check(total===x.count&&keys(x.versions,['path','sha256'])&&x.versions.path==='veri-surumleri.json'&&HEX.test(x.versions.sha256),'index_total');
 const copy={...x};delete copy.release;
 check(await hash(encoder.encode(canonical(copy)+'\n'))===x.release,'index_digest');
 return x;
}
function textOrNull(v){return v===null||typeof v==='string'&&v.length>0&&v.length<=512}
function validatePackage(x,code,kind,count,expectedIds,format){
 check(locked(x)&&x.format===format&&keys(x,['format','province','type','synthetic','publication_approved','records'])&&x.province===code&&x.type===kind&&Array.isArray(x.records)&&x.records.length===count,'package_schema');
 const seen=new Set(),required=['id','name','province_code','district_id','district_name','lat','lon','type','category','synthetic','publication_approved'],allowed=new Set([...required,'brand','muzekart','donem','charge_kw','charge_type']);
 for(const r of x.records){
  check(object(r)&&required.every(k=>Object.hasOwn(r,k))&&Object.keys(r).every(k=>allowed.has(k))&&r.synthetic===true&&r.publication_approved===false&&validId(r.id,kind,format)&&!seen.has(r.id),'record_identity');
  seen.add(r.id);
  check(r.province_code===code&&r.type===kind&&typeof r.name==='string'&&r.name.startsWith('Sentetik ')&&r.name.length<=512&&textOrNull(r.category),'record_scope');
  check(Number.isFinite(r.lat)&&r.lat>=35&&r.lat<=43&&Number.isFinite(r.lon)&&r.lon>=25&&r.lon<=46,'record_coordinate');
  check((r.district_id===null&&r.district_name===null)||(typeof r.district_id==='string'&&r.district_id.startsWith('demo-')&&typeof r.district_name==='string'&&r.district_name.length>0&&r.district_name.length<=512),'record_district');
  for(const k of ['brand','donem'])if(Object.hasOwn(r,k))check(textOrNull(r[k]),'record_attribute');
  if(Object.hasOwn(r,'muzekart'))check(r.muzekart===null||typeof r.muzekart==='boolean','record_attribute');
  if(Object.hasOwn(r,'charge_kw'))check(r.charge_kw===null||Number.isFinite(r.charge_kw)&&r.charge_kw>0&&r.charge_kw<=100000,'record_attribute');
  if(Object.hasOwn(r,'charge_type'))check([null,'AC','DC','AC/DC'].includes(r.charge_type),'record_attribute');
 }
 check(expectedIds.length===seen.size&&expectedIds.every(id=>seen.has(id)),'identity_directory_mismatch');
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
// Each HTTP data root has its own pinned index; queries and page names do not affect scope.
const SESSION='turkiye-atlasi:synthetic-index:v3:'+new URL('./preview-data/',location.href).href;
let pinnedIndex=null;
async function loadIndex(refresh=false){
 if(!refresh&&pinnedIndex)return pinnedIndex;
 let previous=pinnedIndex?.release;
 if(!globalThis.ATLAS_PREVIEW_BYTES){
  let cached=null;try{cached=sessionStorage.getItem(SESSION)}catch{}
  if(cached&&cached.length<=128*1024){try{const valid=await validateIndex(JSON.parse(cached));previous=previous||valid.release;if(!refresh){pinnedIndex=valid;return pinnedIndex}}catch{}}
 }
 const next=await validateIndex(parse(await read('index.json',128*1024)));
 pinnedIndex=next;
 if(!globalThis.ATLAS_PREVIEW_BYTES)try{sessionStorage.setItem(SESSION,JSON.stringify(next))}catch{}
 if(previous&&previous!==next.release)window.dispatchEvent(new CustomEvent('atlas-release-change',{detail:next.release}));
 return next;
}
// Journey explicitly loads the small synthetic pilot; discovery still lazy-loads a single package.
async function fetchAll(index){
  const rows=[],seen=new Set();
  for(const p of index.provinces)for(const c of p.categories){
   if(!c.count)continue;
   const bytes=await read('releases/'+index.release+'/'+c.path,2*1024*1024);
   check(await hash(bytes)===c.sha256,'package_digest');
   for(const row of validatePackage(parse(bytes),p.code,c.type,c.count,c.ids,index.format)){
    check(!seen.has(row.id),'global_duplicate');seen.add(row.id);rows.push(row);
   }
  }
  check(rows.length===index.count,'index_total');
  return {release:index.release,rows};
}
async function migrationPlan(index,items){
 check(index.format===V2,'migration_version');
 const bytes=await read('releases/'+index.release+'/'+index.migration.path,128*1024);
 check(await hash(bytes)===index.migration.sha256,'migration_digest');
 const doc=parse(bytes),fields=['id','type','province_code','name','district_name'];
 check(keys(doc,['format','synthetic','publication_approved','from_release','entries'])&&doc.format==='atlas-synthetic-migration-v1'&&doc.synthetic===true&&doc.publication_approved===false&&doc.from_release===LEGACY_RELEASE&&Array.isArray(doc.entries)&&doc.entries.length===index.count,'migration_schema');
 const {rows}=await fetchAll(index),targets=new Map(rows.map(r=>[r.id,r])),mapping=new Map(),used=new Set();
 for(const e of doc.entries){
  check(keys(e,['old','new_id'])&&keys(e.old,fields)&&validId(e.old.id,e.old.type,FORMAT)&&KINDS.includes(e.old.type)&&Object.hasOwn(PROVINCES,e.old.province_code)&&STABLE.test(e.new_id)&&!mapping.has(e.old.id)&&!used.has(e.new_id),'migration_entry');
  const target=targets.get(e.new_id);
  check(target&&fields.filter(k=>k!=='id').every(k=>e.old[k]===target[k]),'migration_target');
  mapping.set(e.old.id,e);used.add(e.new_id);
 }
 const next=items.map(item=>{
  if(STABLE.test(item.id)){check(AtlasFavorites.matches(item,targets.get(item.id),index.release),'migration_unresolved');return item}
  const e=mapping.get(item.id);check(e&&item.release===LEGACY_RELEASE&&fields.every(k=>item[k]===e.old[k]),'migration_unresolved');
  const row=targets.get(e.new_id);return {...Object.fromEntries(fields.map(k=>[k,row[k]])),release:index.release};
 });
 check(new Set(next.map(x=>x.id)).size===next.length,'migration_duplicate');
 return next;
}
globalThis.AtlasPreviewData=Object.freeze({
 async all(refresh=false){
  const index=await loadIndex(refresh);
  try{return await fetchAll(index)}catch(e){
   if(refresh||globalThis.ATLAS_PREVIEW_BYTES||!['http_404','package_digest'].includes(e.message))throw e;
   const next=await loadIndex(true);
   if(next.release===index.release)throw e;
   return fetchAll(next);
  }
 }
});
if(!document.getElementById('explore-province'))return;
const $=id=>document.getElementById(id);
const province=$('explore-province'),kind=$('explore-kind'),district=$('explore-district'),query=$('explore-query'),cards=$('explore-cards'),state=$('explore-state'),summary=$('explore-summary'),retry=$('explore-retry'),tabs=$('explore-tabs');
let index=null,records=[],generation=0,ready=false,pendingFavorite=null;
let visibleRows=[],selectedId=null,activeGroup=null,liveMap=null,liveLayer=null,liveLoading=false;
const mapPins=$('map-pins'),mapSelection=$('map-selection'),mapPlot=$('map-plot'),mapOnline=$('map-online');
function el(tag,content,cls){const node=document.createElement(tag);if(content!==undefined)node.textContent=content;if(cls)node.className=cls;return node}
function option(value,label){const node=el('option',label);node.value=value;return node}
function message(text,error=false){state.textContent=text;state.dataset.error=String(error);retry.hidden=!error}
function districtOptions(){district.replaceChildren(option('','Tüm ilçeler'));const d=new Map();for(const r of records)d.set(r.district_id??'unknown',r.district_name??'İlçesi bilinmiyor');for(const [id,name] of [...d].sort((a,b)=>a[1].localeCompare(b[1],'tr')))district.append(option(id,name))}
function groups(rows){
 const grouped=new Map();
 for(const row of rows){const key=row.lat+','+row.lon;if(!grouped.has(key))grouped.set(key,{key,lat:row.lat,lon:row.lon,rows:[]});grouped.get(key).rows.push(row)}
 return [...grouped.values()];
}
function focusRow(id,scroll){
 if(!visibleRows.some(r=>r.id===id))return;
 selectedId=id;const row=visibleRows.find(r=>r.id===id);activeGroup=row.lat+','+row.lon;
 updateSelection();
 if(scroll){const card=[...cards.children].find(c=>c.dataset.recordId===id);card?.scrollIntoView({block:'nearest'});card?.querySelector('button')?.focus({preventScroll:true})}
}
function chooseGroup(g){
 activeGroup=g.key;selectedId=g.rows.length===1?g.rows[0].id:null;updateSelection();
}
function updateSelection(){
 for(const card of cards.children)card.dataset.selected=String(card.dataset.recordId===selectedId);
 for(const pin of mapPins.querySelectorAll('button'))pin.setAttribute('aria-pressed',String(pin.dataset.group===activeGroup));
 mapSelection.replaceChildren();const g=groups(visibleRows).find(g=>g.key===activeGroup);
 if(!g)return;
 mapSelection.append(el('p',g.rows.length===1?'Seçili örnek kayıt':'Aynı koordinattaki '+g.rows.length+' ayrı örnek kayıt'));
 for(const r of g.rows){const b=el('button',r.name);b.type='button';b.setAttribute('aria-pressed',String(r.id===selectedId));b.addEventListener('click',()=>focusRow(r.id,true));mapSelection.append(b)}
}
function mapBounds(gs){
 const lat0=gs.reduce((n,g)=>n+g.lat,0)/gs.length,lon0=gs.reduce((n,g)=>n+g.lon,0)/gs.length;
 const xy=g=>[(g.lon-lon0)*111320*Math.cos(lat0*Math.PI/180),(g.lat-lat0)*111320];
 const points=gs.map(xy),xs=points.map(p=>p[0]),ys=points.map(p=>p[1]),minx=Math.min(...xs),maxx=Math.max(...xs),miny=Math.min(...ys),maxy=Math.max(...ys);
 const w=mapPlot.clientWidth||300,h=mapPlot.clientHeight||260;
 const scale=Math.min(Math.max(w-80,50)/Math.max(maxx-minx,100),Math.max(h-80,50)/Math.max(maxy-miny,100));
 return {scale,project:g=>{const [x,y]=xy(g);return [50+(x-(minx+maxx)/2)*scale/w*100,50-(y-(miny+maxy)/2)*scale/h*100]}};
}
function drawMap(rows){
 visibleRows=rows;const gs=groups(rows);
 if(!rows.some(r=>r.id===selectedId))selectedId=null;
 if(!gs.some(g=>g.key===activeGroup))activeGroup=null;
 $('map-count').textContent=rows.length+' kayıt · '+gs.length+' konum';mapPins.replaceChildren();$('map-scale').textContent='';
 if(!gs.length)mapPins.append(el('span','Gösterilecek örnek konum yok.','map-empty'));
 else{
  const bounds=mapBounds(gs);
  $('map-scale').textContent='≈ '+Math.round(80/bounds.scale)+' m / 80 px';
  for(const g of gs){const b=el('button',g.rows.length===1?'●':String(g.rows.length),'map-pin');b.type='button';b.dataset.group=g.key;b.dataset.kind=g.rows[0].type;
   b.setAttribute('aria-label',g.rows.map(r=>r.name).join(', '));const [x,y]=bounds.project(g);b.style.left=x+'%';b.style.top=y+'%';b.addEventListener('click',()=>chooseGroup(g));mapPins.append(b)}
 }
 updateSelection();refreshLive();
}
function refreshLive(){
 if(!liveMap)return;liveLayer.clearLayers();const gs=groups(visibleRows);
 for(const g of gs){const marker=L.circleMarker([g.lat,g.lon],{radius:11,color:'#fff',weight:2,fillColor:({gezi:'#166345',lezzet:'#9a4b12',akaryakit:'#2455a7',sarj:'#6944a9'})[g.rows[0].type],fillOpacity:1}).addTo(liveLayer);marker.on('click',()=>chooseGroup(g));const popup=el('div');for(const r of g.rows){const b=el('button',r.name);b.type='button';b.addEventListener('click',()=>focusRow(r.id,true));popup.append(b)}marker.bindPopup(popup)}
 if(gs.length)liveMap.fitBounds(gs.map(g=>[g.lat,g.lon]),{padding:[35,35],maxZoom:15});
}
function loadResource(tag,props){return new Promise((resolve,reject)=>{const n=document.createElement(tag);Object.assign(n,props);n.onload=resolve;n.onerror=reject;document.head.append(n)})}
mapOnline.addEventListener('click',async()=>{
 if(liveLoading||liveMap)return;
 // Local files retain the offline diagram; no tile requests from opaque file origins.
 if(!['http:','https:'].includes(location.protocol)){$('map-note').textContent='Yerel HTML sürümünde çevrimdışı şema kullanılır. Sokak haritası HTTP(S) üzerinden açılan web sürümünde kullanılabilir.';return}
 liveLoading=true;mapOnline.disabled=true;$('map-note').textContent='Sokak haritası yükleniyor…';
 try{
  await Promise.all([loadResource('link',{rel:'stylesheet',href:'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css',integrity:'sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=',crossOrigin:'anonymous'}),loadResource('script',{src:'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js',integrity:'sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=',crossOrigin:'anonymous'})]);
  $('map-live').hidden=false;liveMap=L.map('map-live').setView([40.7,30.1],9);liveLayer=L.layerGroup().addTo(liveMap);
  const tiles=L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'}).addTo(liveMap);
  $('map-note').textContent='OpenStreetMap zemini · pinler sentetiktir, gerçek yol tarifi değildir.';tiles.on('tileerror',()=>{$('map-note').textContent='Harita zemini yüklenemedi. Çevrimdışı şema kullanılabilir.'});
  refreshLive();liveMap.invalidateSize();
 }catch(e){if(liveMap){liveMap.remove();liveMap=null;liveLayer=null}$('map-live').hidden=true;$('map-note').textContent='Çevrimiçi harita yüklenemedi. Çevrimdışı şema kullanılabilir.';mapOnline.disabled=false}finally{liveLoading=false}
});
$('map-toggle').addEventListener('click',()=>{const body=$('map-body'),hide=!body.hidden;body.hidden=hide;$('map-toggle').textContent=hide?'Haritayı göster':'Haritayı gizle';$('map-toggle').setAttribute('aria-expanded',String(!hide));if(!hide){drawMap(visibleRows);liveMap?.invalidateSize()}});
$('map-reset').addEventListener('click',()=>{selectedId=activeGroup=null;drawMap(visibleRows)});
window.addEventListener('resize',()=>{if(!$('map-body').hidden)drawMap(visibleRows)});
// Opt-in V3 mode uses the existing map and page shell without touching legacy favorites.
const scaleMode=new URLSearchParams(location.search).get('veri')==='v3'&&!globalThis.ATLAS_PREVIEW_BYTES;
if(!globalThis.ATLAS_PREVIEW_BYTES&&['http:','https:'].includes(location.protocol)){
 const switchLink=el('a',scaleMode?'Küçük örnek veri ekranına dön':'Parçalı veri önizlemesini aç','favorite-open');
 switchLink.href=scaleMode?'./kesfet.html':'./kesfet.html?veri=v3';$('explore-state').before(switchLink);
}
if(scaleMode){
 const notice=el('p','V3 parçalı sentetik önizleme. Arama yalnız yüklenen veri sayfasında; harita yalnız gösterilen 50 kartı kapsar. V3 favorileri ayrı saklanır; eski favoriler otomatik aktarılmaz.','notice');
 $('explore-state').before(notice);
 $('favorites-link').href='./favoriler.html?veri=v3';mapOnline.hidden=true;
 $('map-note').textContent='Çevrimdışı şema · yalnız bu kart sayfasındaki sentetik pinler.';
 query.placeholder='Bu veri sayfasında ad ara';query.maxLength=120;
 const pagination=el('div',undefined,'trip-actions'),prev=el('button','Önceki 50'),next=el('button','Sonraki 50');
 prev.id='scale-prev';next.id='scale-next';prev.type=next.type='button';pagination.append(prev,next);cards.after(pagination);
 let reader=null,directory=null,result=null,chunk=0,token=0,controller=null;
 const normalize=s=>s.toLocaleLowerCase('tr').normalize('NFD').replace(/\p{M}/gu,'').replaceAll('ı','i').trim();
 const labelCode=code=>PROVINCES[code]||'İl '+code;
 function lock(){prev.disabled=next.disabled=query.disabled=true;cards.replaceChildren();drawMap([]);summary.textContent=''}
 function begin(){controller?.abort();controller=new AbortController();const ticket=++token;result=null;chunk=0;query.value='';lock();message('Parçalı veri doğrulanıyor…');return {ticket,signal:controller.signal}}
 function fail(e,ticket){if(ticket!==token)return;lock();message('V3 veri doğrulanamadı. Örnek kayıt gösterilmiyor. ('+e.message+')',true)}
 function matches(){const q=normalize(query.value);return result.records.filter(r=>normalize(r.name).includes(q))}
 function refreshScaleFavorites(){
  const saved=AtlasFavorites.read();
  $('favorites-link').textContent='♡ V3 Favoriler · '+saved.items.length;
  $('favorite-feedback').textContent=AtlasFavorites.message(saved.status);
  for(const b of cards.querySelectorAll('.favorite-toggle')){
   const row=result?.records.find(r=>r.id===b.dataset.recordId),item=saved.items.find(x=>x.id===b.dataset.recordId);
   const active=!!item&&AtlasFavorites.matches(item,row,reader?.index.release);
   b.textContent=active?'♥ Favoride':item?'Favori incele':'♡ Favoriye ekle';b.setAttribute('aria-pressed',String(active));
  }
 }
 window.addEventListener('atlas-favorites-change',refreshScaleFavorites);
 function show(){
  if(!result)return;
  const matched=matches(),start=chunk*50,rows=matched.slice(start,start+50),filtered=!!query.value.trim();
  cards.replaceChildren();selectedId=activeGroup=null;
  for(const row of rows){
   const article=el('article',undefined,'explore-card');article.dataset.recordId=row.id;
   article.append(el('small',LABELS[row.type]+' · '+labelCode(row.province_code)+' · '+row.district_id,'explore-meta'),el('h2',row.name),el('small','Sentetik kayıt · gerçek konum değildir','explore-meta'));
   const button=el('button','Haritada göster','map-card-button');button.type='button';button.addEventListener('click',()=>{if($('map-body').hidden)$('map-toggle').click();focusRow(row.id,false);$('map-plot').scrollIntoView({block:'nearest'})});const fav=el('button','♡ Favoriye ekle','favorite-toggle');fav.type='button';fav.dataset.recordId=row.id;
   fav.addEventListener('click',async()=>{fav.disabled=true;const saved=await AtlasFavorites.toggle(row,reader.index.release);fav.disabled=false;refreshScaleFavorites();if(saved.status!=='ok')$('favorite-feedback').textContent=AtlasFavorites.message(saved.status)});
   article.append(button,fav);cards.append(article);
  }
  drawMap(rows);refreshScaleFavorites();const from=rows.length?(filtered?start:result.offset+start)+1:0;
  summary.textContent=filtered?matched.length+' eşleşme · '+(rows.length?from+'–'+(from+rows.length-1):'0'):' '+from+'–'+(rows.length?from+rows.length-1:0)+' / '+result.count+' kayıt · veri sayfası '+(result.page+1)+'/'+result.pages;
  prev.disabled=filtered?chunk===0:result.page===0&&chunk===0;
  next.disabled=filtered?start+50>=matched.length:result.page===result.pages-1&&start+50>=matched.length;
  query.disabled=false;message(rows.length?'Doğrulanmış sentetik kayıtlar.':'Bu veri sayfasında eşleşme yok.');
 }
 function tabsUpdate(){for(const button of tabs.children){const n=directory?.groups.filter(g=>g.kind===button.dataset.kind).reduce((sum,g)=>sum+g.count,0)||0;button.disabled=!reader||!directory;button.textContent=LABELS[button.dataset.kind]+' · '+n;button.setAttribute('aria-pressed',String(button.dataset.kind===kind.value))}}
 function fillDistricts(){const groups=directory?.groups.filter(g=>g.kind===kind.value)||[];district.replaceChildren(...groups.map(g=>option(g.district,g.district+' · '+g.count)));district.disabled=!groups.length;tabsUpdate()}
 async function loadPage(n=0,last=false){
  const {ticket,signal}=begin();
  if(!district.value){message('Bu il ve kategoride örnek veri yok.');return}
  try{const data=await reader.page(province.value,kind.value,district.value,n,signal);if(ticket!==token)return;if(!data){message('Bu veri sayfasında kayıt yok.');return}result=data;chunk=last?Math.floor((data.records.length-1)/50):0;show()}catch(e){fail(e,ticket)}
 }
 async function chooseProvince(preferredKind=kind.value){
  const {ticket,signal}=begin();directory=null;district.replaceChildren();district.disabled=true;tabsUpdate();
  try{const d=await reader.province(province.value,signal);if(ticket!==token)return;directory=d;
   if(!d){message('Bu ilde örnek veri yok.');return}
   if(KINDS.includes(preferredKind))kind.value=preferredKind;fillDistricts();await loadPage();
  }catch(e){fail(e,ticket)}
 }
 async function bootScale(){
  const {ticket,signal}=begin();reader=null;directory=null;province.disabled=true;district.disabled=true;tabsUpdate();
  try{
   const value=await AtlasScaleReader.open(signal);if(ticket!==token)return;reader=value;
   const codes=Object.keys(value.index.provinces).sort();province.replaceChildren(...codes.map(c=>option(c,labelCode(c))));
   if(!codes.length){message('Bu sürümde örnek kayıt yok.');return}
   const params=new URLSearchParams(location.search);province.value=codes.includes(params.get('il'))?params.get('il'):codes.includes('41')?'41':codes[0];
   province.disabled=false;
   if(params.has('favori')){
    const item=AtlasFavorites.read().items.find(x=>x.id===params.get('favori'));
    if(!item||item.release!==value.index.release){message('Favori bu veri sürümünde doğrulanamadı; kayıt korunuyor.',true);return}
    const hit=await value.resolve(item.id,signal);if(ticket!==token)return;
    if(!hit||!AtlasFavorites.matches(item,hit.record,hit.release)){message('Favori kimliği doğrulanamadı; kayıt korunuyor.',true);return}
    const row=hit.record;province.value=row.province_code;kind.value=row.type;
    directory=await value.province(row.province_code,signal);if(ticket!==token)return;
    fillDistricts();district.value=row.district_id;
    result={release:hit.release,records:[row],offset:0,page:0,pages:1,count:1};show();focusRow(row.id,false);message('Kaydedilmiş favori kimliği doğrulandı. Filtre seçerek diğer örneklere dönebilirsin.');return;
   }
   await chooseProvince(KINDS.includes(params.get('tur'))?params.get('tur'):'sarj');
  }catch(e){fail(e,ticket)}
 }
 kind.replaceChildren(...KINDS.map(k=>option(k,LABELS[k])));kind.value='sarj';
 for(const k of KINDS){const b=el('button',LABELS[k]);b.type='button';b.dataset.kind=k;b.disabled=true;b.addEventListener('click',()=>{kind.value=k;fillDistricts();loadPage()});tabs.append(b)}
 province.addEventListener('change',()=>chooseProvince());district.addEventListener('change',()=>loadPage());
 query.addEventListener('input',()=>{chunk=0;show()});
 prev.addEventListener('click',()=>{if(!result)return;if(chunk>0){chunk--;show()}else if(!query.value.trim()&&result.page>0)loadPage(result.page-1,true)});
 next.addEventListener('click',()=>{if(!result)return;if((chunk+1)*50<matches().length){chunk++;show()}else if(!query.value.trim()&&result.page+1<result.pages)loadPage(result.page+1)});
 retry.addEventListener('click',bootScale);bootScale();return;
}
const advanced=$('advanced-filters'),advancedFields=$('advanced-fields');
function clearAdvanced(){advanced.hidden=true;advancedFields.replaceChildren();$('advanced-note').textContent=''}
function valuesFor(field){return [...new Set(records.map(r=>r[field]).filter(v=>typeof v==='string'&&v.length))].sort((a,b)=>a.localeCompare(b,'tr'))}
function addFilter(id,label,choices){
 const wrap=el('label',label),select=el('select');select.id='filter-'+id;select.append(option('','Tümü'));
 for(const [value,label] of choices)select.append(option(value,label));
 select.addEventListener('change',render);wrap.append(select);advancedFields.append(wrap);
}
function attributeFilter(field,label,unknown){
 const choices=valuesFor(field).map(v=>['v:'+v,v]);
 if(records.some(r=>r[field]==null))choices.push(['missing',unknown]);
 addFilter(field,label,choices);
}
function setupAdvanced(){
 clearAdvanced();if(!records.length)return;
 const type=kind.value;
 if(type==='gezi'){
  attributeFilter('category','Mekân türü','Türü bilinmiyor');
  addFilter('muzekart','Müzekart',[['yes','Geçerli olarak işaretli'],['unknown','Bilgi yok'],['no','Geçersiz olarak işaretli']]);
  attributeFilter('donem','Tarihî dönem','Dönemi bilinmiyor');
  $('advanced-note').textContent='Müzekart bilgisi yoksa geçersiz sayılmaz.';
 }else if(type==='lezzet'){
  attributeFilter('category','Mekân / yemek kategorisi','Kategorisi bilinmiyor');
  $('advanced-note').textContent='Yalnız kaynakta bulunan kategori adları kullanılır.';
 }else{
  attributeFilter('brand',type==='sarj'?'Şarj ağı':'Akaryakıt markası','Markası bilinmiyor');
  if(type==='sarj'){
   addFilter('charge_type','Şarj türü',[['AC','AC (AC/DC dahil)'],['DC','DC (AC/DC dahil)'],['AC/DC','AC ve DC'],['unknown','Türü bilinmiyor']]);
   addFilter('charge_kw','Şarj gücü',[['22','En az 22 kW'],['50','En az 50 kW'],['100','En az 100 kW'],['150','En az 150 kW'],['unknown','Gücü bilinmiyor']]);
   $('advanced-note').textContent='AC/DC iki türü de içerir. Bilinmeyen güç, minimum kW filtresini geçmez.';
  }
 }
 advanced.hidden=false;
}
function advancedMatch(r){
 const value=id=>$('filter-'+id)?.value||'';
 for(const field of ['category','brand','donem']){
  const v=value(field);if(v&&(v==='missing'?r[field]!=null:'v:'+r[field]!==v))return false;
 }
 const m=value('muzekart');if(m&&(m==='unknown'?r.muzekart!=null:m==='yes'?r.muzekart!==true:r.muzekart!==false))return false;
 const t=value('charge_type');if(t&&(t==='unknown'?r.charge_type!=null:t==='AC/DC'?r.charge_type!=='AC/DC':r.charge_type!==t&&r.charge_type!=='AC/DC'))return false;
 const kw=value('charge_kw');if(kw&&(kw==='unknown'?r.charge_kw!=null:!Number.isFinite(r.charge_kw)||r.charge_kw<Number(kw)))return false;
 return true;
}
$('advanced-reset').addEventListener('click',()=>{for(const s of advancedFields.querySelectorAll('select'))s.value='';render()});
let migrationBusy=false;
const migrationButton=el('button','Eski favorileri yeni kimliklere aktar','favorite-open');migrationButton.type='button';migrationButton.id='favorites-migrate';migrationButton.hidden=true;$('favorite-feedback').after(migrationButton);
migrationButton.addEventListener('click',async()=>{
 if(migrationBusy||index?.format!==V2)return;
 const source=AtlasFavorites.migrationSnapshot(),current=index;
 if(source.status!=='ok'||!source.items.some(x=>LEGACY.test(x.id)))return;
 migrationBusy=true;migrationButton.disabled=true;
 try{
  const next=await migrationPlan(current,source.items);
  check(index===current,'migration_release_changed');
  if(!confirm('Doğrulanan '+next.length+' favori yeni kimliklere aktarılsın mı? Eski listenin ham yedeği cihazında korunacak.'))return;
  const result=await AtlasFavorites.migrate(source.raw,next);
  refreshFavorites();$('favorite-feedback').textContent=result.status==='ok'?'Favoriler aktarıldı. Eski liste yedeklendi.':AtlasFavorites.message(result.status);
 }catch(e){$('favorite-feedback').textContent='Favoriler aktarılmadı. Eski liste korunuyor. ('+e.message+')'}
 finally{migrationBusy=false;migrationButton.disabled=false}
});
function refreshFavorites(){
 const result=AtlasFavorites.read(),saved=new Map(result.items.map(x=>[x.id,x]));
 for(const button of cards.querySelectorAll('.favorite-toggle')){
  const row=records.find(r=>r.id===button.dataset.recordId),item=saved.get(button.dataset.recordId);
  const active=!!item&&AtlasFavorites.matches(item,row,index?.release);
  button.textContent=active?'♥ Favoride':item?'Favori incele':'♡ Favoriye ekle';
  button.setAttribute('aria-pressed',String(active));
 }
 const source=AtlasFavorites.migrationSnapshot();
 migrationButton.hidden=index?.format!==V2||source.status!=='ok'||!source.items.some(x=>LEGACY.test(x.id));
 $('favorites-link').textContent=result.status==='ok'?'♡ Favoriler · '+result.items.length:'♡ Favoriler';
 $('favorite-feedback').textContent=AtlasFavorites.message(result.status);
}
window.addEventListener('atlas-favorites-change',refreshFavorites);
window.addEventListener('atlas-favorite-open',e=>{
 const item=e.detail;if(!index||!item||!AtlasFavorites.read().items.some(x=>x.id===item.id))return;
 openFavorite(item.id);
});
function openFavorite(id){
 const item=AtlasFavorites.read().items.find(x=>x.id===id);
 if(!item){pendingFavorite=null;message('Kayıtlı favori bulunamadı.');return}
 if(!index.provinces.some(p=>p.code===item.province_code)){pendingFavorite=null;message('Favorinin ili bu sürümde yok. Kayıt korunuyor.');return}
 province.value=item.province_code;kind.value=item.type;query.value='';pendingFavorite=id;select();
}
function render(){
 if(!ready)return;
 const needle=query.value.toLocaleLowerCase('tr').trim();
 const visible=records.filter(r=>advancedMatch(r)&&(!district.value||(r.district_id??'unknown')===district.value)&&[r.name,r.category,r.brand,r.district_name].filter(Boolean).join(' ').toLocaleLowerCase('tr').includes(needle));
 cards.replaceChildren();summary.textContent=visible.length+' / '+records.length+' kayıt'+(index.quarantine.rows?' · '+index.quarantine.rows+' karantina':'');
 for(const r of visible){
  const article=el('article',undefined,'explore-card');article.dataset.recordId=r.id;article.append(el('small',LABELS[r.type]+' · '+PROVINCES[r.province_code]+' · '+(r.district_name??'İlçe bilinmiyor'),'explore-meta'),el('h2',r.name));
  const info=[r.category,r.brand,r.muzekart===true?'Müzekart (örnek)':null,r.donem,r.charge_kw!=null?r.charge_kw+' kW':null,r.charge_type].filter(Boolean);
  if(info.length)article.append(el('p',info.join(' · ')));
  article.append(el('small','Sentetik kayıt · Gerçek konum / yol tarifi değildir','explore-meta'));const b=el('button','Haritada göster','map-card-button');b.type='button';b.addEventListener('click',()=>{if($('map-body').hidden)$('map-toggle').click();focusRow(r.id,false);$('map-plot').scrollIntoView({block:'nearest'});[...mapPins.querySelectorAll('button')].find(p=>p.dataset.group===activeGroup)?.focus({preventScroll:true});if(liveMap)liveMap.panTo([r.lat,r.lon])});const actions=el('div',undefined,'explore-card-actions');const fav=el('button','♡ Favoriye ekle','favorite-toggle');fav.type='button';fav.dataset.recordId=r.id;fav.addEventListener('click',async()=>{const release=index.release;fav.disabled=true;const result=await AtlasFavorites.toggle(r,release);fav.disabled=false;refreshFavorites();if(result.status!=='ok')$('favorite-feedback').textContent=AtlasFavorites.message(result.status);else $('favorite-feedback').textContent=result.items.some(x=>x.id===r.id)?'Favorilere eklendi.':'Favorilerden çıkarıldı.'});actions.append(b,fav);article.append(actions);cards.append(article);
 }
 drawMap(visible);refreshFavorites();
 message(visible.length?'':records.length?'Filtrelerine uyan kayıt yok.':'Bu il ve kategoride örnek veri yok. Diğer kategorileri seçebilirsin.');
}
function updateTabs(){for(const b of tabs.querySelectorAll('button')){const c=index?.provinces.find(p=>p.code===province.value)?.categories.find(c=>c.type===b.dataset.kind);b.setAttribute('aria-pressed',String(kind.value===b.dataset.kind));b.textContent=LABELS[b.dataset.kind]+(c?' · '+c.count:'')}}
async function select(){
 const ticket=++generation,target=pendingFavorite;ready=false;records=[];clearAdvanced();cards.replaceChildren();drawMap([]);summary.textContent='';districtOptions();updateTabs();message('Veri yükleniyor…');
 try{
  const p=index.provinces.find(p=>p.code===province.value),c=p?.categories.find(c=>c.type===kind.value);check(c,'selection');
  let rows=[];
  if(c.count){const bytes=await read('releases/'+index.release+'/'+c.path,2*1024*1024);check(await hash(bytes)===c.sha256,'package_digest');rows=validatePackage(parse(bytes),p.code,c.type,c.count,c.ids,index.format)}
  if(ticket!==generation)return;
  records=rows;ready=true;districtOptions();setupAdvanced();render();
  if(target){const item=AtlasFavorites.read().items.find(x=>x.id===target),row=rows.find(r=>r.id===target);pendingFavorite=null;if(item&&row&&AtlasFavorites.matches(item,row,index.release)){query.value='';render();focusRow(target,true)}else $('favorite-feedback').textContent='Favori bu sürümde doğrulanamadı (kimlik, sürüm veya konum değişmiş olabilir). Kayıt korunuyor.'}
 }catch(e){if(ticket!==generation)return;message('Veri doğrulanamadı. Kayıt gösterilmiyor. ('+e.message+')',true)}
}
async function boot(refresh=false){
 const previous={province:province.value,kind:kind.value};const ticket=++generation;index=null;ready=false;clearAdvanced();cards.replaceChildren();records=[];drawMap([]);summary.textContent='';districtOptions();province.disabled=kind.disabled=district.disabled=query.disabled=true;for(const b of tabs.querySelectorAll('button'))b.disabled=true;message('Veri dizini yükleniyor…');
 try{
  const x=await loadIndex(refresh);if(ticket!==generation)return;index=x;
  province.replaceChildren(...x.provinces.map(p=>option(p.code,p.name)));kind.replaceChildren(...KINDS.map(k=>option(k,LABELS[k])));
  const params=new URLSearchParams(location.search);const code=refresh?previous.province:params.get('il'),type=refresh?previous.kind:params.get('tur');if(Object.hasOwn(PROVINCES,code))province.value=code;if(KINDS.includes(type))kind.value=type;if(!refresh&&ID.test(params.get('favori')||''))pendingFavorite=params.get('favori');
  province.disabled=kind.disabled=district.disabled=query.disabled=false;for(const b of tabs.querySelectorAll('button'))b.disabled=false;if(pendingFavorite)openFavorite(pendingFavorite);else select();
 }catch(e){if(ticket!==generation)return;message('Örnek veri dizini açılamadı. ('+e.message+')',true)}
}
for(const k of KINDS){const b=el('button',LABELS[k]);b.type='button';b.dataset.kind=k;b.addEventListener('click',()=>{pendingFavorite=null;kind.value=k;select()});tabs.append(b)}
province.addEventListener('change',()=>{pendingFavorite=null;select()});kind.addEventListener('change',()=>{pendingFavorite=null;select()});district.addEventListener('change',render);query.addEventListener('input',render);retry.addEventListener('click',()=>boot(true));refreshFavorites();boot();
})();
