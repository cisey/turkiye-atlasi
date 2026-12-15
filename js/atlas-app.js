/* One real card/favorite path. Inactive until a trusted shell pin is installed. */
(() => {
'use strict';
const pin=document.querySelector('meta[name="atlas-data-pin"]');
const review=!pin&&location.protocol==='file:'?document.getElementById('atlas-local-review'):null;
if(!pin&&!review)return;
let previewSaved=[];
const main=document.querySelector('main'), favorites=!!document.getElementById('favorites-panel');
const KEY='turkiye-atlasi:favorites:v1', ID=/^place:[a-f0-9]{32}$/;
const provinces={'41':'Kocaeli','54':'Sakarya'};
const labels={gezi:'Gezi',lezzet:'Lezzet',akaryakit:'Akaryakıt',sarj:'Şarj'};
const node=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e};
const link=(label,href)=>{const a=node('a',label,'favorite-open');a.href=href;a.target='_blank';a.rel='noopener noreferrer';return a};
const status=node('p',review?'Yerel inceleme yükleniyor…':'Onaylı veri yükleniyor…','notice');status.setAttribute('role','status');
const list=node('section');const controls=node('section',undefined,'explore-controls');
main.replaceChildren(node('h1',favorites?'Favoriler':'Türkiye Atlası · Keşfet'),status,controls,list);
let reader=null,current=[],generation=0,controller=null;
function saved(){
 if(review)return previewSaved;
 const raw=localStorage.getItem(KEY);if(raw===null)return [];
 if(raw.length>128*1024)throw Error('favorite_budget');
 const x=AtlasReader.parseJSON(raw);
 if(!Array.isArray(x)||x.length>500||x.some(r=>!r||Object.keys(r).length!==3||typeof r.id!=='string'||!ID.test(r.id)||typeof r.name!=='string'||r.name.length>512||typeof r.path!=='string'||!/^iller\/(0[1-9]|[1-7][0-9]|8[01])\/(gezi|lezzet|akaryakit|sarj)\/[0-9]{4}\.json$/.test(r.path))||new Set(x.map(r=>r.id)).size!==x.length)throw Error('favorite_invalid');
 return x;
}
async function mutate(fn){
 if(review){previewSaved=fn(previewSaved);return;}
 if(!navigator.locks?.request)throw Error('favorite_lock_unavailable');
 await navigator.locks.request(KEY,()=>{const x=fn(saved());if(x.length>500)throw Error('favorite_limit');localStorage.setItem(KEY,JSON.stringify(x))});
}
function card(r,path,ids){
 const e=node('article',undefined,'favorite-card');e.append(node('h2',r.name),node('p',labels[r.type]+' · '+r.category+' · '+(provinces[r.province_code]||'İl '+r.province_code)+(r.district_name?' / '+r.district_name:''),'explore-meta'));
 e.append(node('p',r.location_tier===1?(review?'Kurum/yer kimliği incelemesi · Konum gösterilmiyor':'Kurum doğrulandı · Konum gösterilmiyor'):r.location_tier===2?'Konum doğrulandı · Giriş bilinmiyor':'Doğrulanmış ulaşım hedefi mevcut','explore-meta'));
 const action=node('div',undefined,'favorite-actions');for(const a of review?[{label:'Resmî kaynak',href:r.links.source_url}]:AtlasReader.actions(r))action.append(link(a.label,a.href));
 if(review)for(const c of r.coordinate_review||[]){if(Number.isFinite(c.lat)&&Number.isFinite(c.lon)&&c.lat>=35&&c.lat<=43&&c.lon>=25&&c.lon<=46)action.append(link(c.label,'https://www.openstreetmap.org/?mlat='+c.lat+'&mlon='+c.lon+'#map=18/'+c.lat+'/'+c.lon));}
 const attrs=Object.entries(r.attributes).filter(([,v])=>v!==null);
 if(attrs.length)e.append(node('p',attrs.map(([k,v])=>({brand:'Marka',muzekart:'Müzekart',charge_kw:'Güç (kW)',charge_type:'Şarj türü',station_features:'Özellikler'}[k])+': '+(typeof v==='boolean'?(v?'Evet':'Hayır'):Array.isArray(v)?v.join(', '):v)).join(' · '),'explore-meta'));
 const credits=review?['Yayın onayı yok · '+(r.review_note||'Fiziksel konum ve erişim bekliyor')]:[...new Set(Object.values(r.provenance.fields).flat().map(d=>d.attribution||d.source+' · '+d.license))];e.append(node('p',credits.join(' · '),'explore-meta'));
 const button=node('button',ids.has(r.id)?'Favoriden çıkar':'Favoriye ekle');button.type='button';
 button.onclick=async()=>{try{await mutate(x=>x.some(v=>v.id===r.id)?x.filter(v=>v.id!==r.id):[...x,{id:r.id,name:r.name,path}]);if(favorites)await renderFavorites();else render();}catch{status.textContent='Favori değiştirilemedi; mevcut kayıtlar korundu.'}};
 action.append(button);e.append(action);return e;
}
const select=node('select'),query=node('input'),prev=node('button','Önceki'),next=node('button','Sonraki'),category=node('select'),only=node('button','Favoriler');
let onlyFavorites=false;
let descriptors=[],page=0;
function render(){
 let ids=new Set();try{ids=new Set(saved().map(r=>r.id))}catch{status.textContent='Favori deposu okunamadı; hiçbir kayıt değiştirilmedi.'}
 const q=query.value.trim().toLocaleLowerCase('tr');list.replaceChildren();
 for(const r of current.filter(r=>(!review||(!category.value||r.category===category.value)&&(!onlyFavorites||ids.has(r.id)))&&(!q||[r.name,r.category,r.district_name||'',r.attributes.brand||''].some(v=>v.toLocaleLowerCase('tr').includes(q)))))list.append(card(r,descriptors[page].path,ids));
 if(!list.childElementCount)list.append(node('p','Bu sayfada eşleşen mekân yok.'));
 prev.disabled=page===0;next.disabled=page>=descriptors.length-1;
 if(review)status.textContent=list.querySelectorAll('article').length+' / '+current.length+' mekân · Yayın dışı yerel inceleme';
}
async function load(){
 const ticket=++generation;controller?.abort();controller=new AbortController();current=[];list.replaceChildren();status.textContent='Veri doğrulanıyor…';prev.disabled=true;next.disabled=true;
 try{const d=descriptors[page];const records=d?await reader.part(d.path,controller.signal):[];if(ticket!==generation)return;current=records;status.textContent=d?'Sayfa '+(page+1)+' / '+descriptors.length+' · '+records.length+' kayıt · Arama bu sayfada':'Onaylı kayıt yok';render()}catch{if(ticket===generation)status.textContent='Veri doğrulanamadı. Yanlış veya eski kayıt gösterilmiyor.'}
}
async function renderFavorites(){
 const ticket=++generation;list.replaceChildren();
 let items;try{items=saved()}catch{status.textContent='Favoriler okunamadı; mevcut kayıtlar silinmedi.';return}
 status.textContent=items.length+' kayıtlı favori';
 const grouped=new Map();for(const i of items){if(!grouped.has(i.path))grouped.set(i.path,[]);grouped.get(i.path).push(i)}
 for(const [path,group] of grouped){
  let rows=[];try{rows=await reader.part(path)}catch{}
  if(ticket!==generation)return;
  for(const i of group){const r=rows.find(r=>r.id===i.id);if(r)list.append(card(r,path,new Set([i.id])));else{
   const e=node('article',undefined,'favorite-card');e.append(node('h2',i.name),node('p','Bu sürümde doğrulanamadı; favori korunuyor, konum gösterilmiyor.'));
   const remove=node('button','Favoriden çıkar');remove.onclick=async()=>{try{await mutate(x=>x.filter(v=>v.id!==i.id));renderFavorites()}catch{status.textContent='Favori değiştirilemedi.'}};e.append(remove);list.append(e);
  }}
 }
}
(async()=>{
 try{
  if(review){
   const rows=JSON.parse(review.textContent);
   if(!Array.isArray(rows)||rows.length>500||rows.some(r=>!ID.test(r.id)||!provinces[r.province_code]||r.type!=='gezi'||r.location_tier!==1||r.lat!==null||r.lon!==null||r.access_points.length||!/^https:\/\//.test(r.links.source_url)||r.links.official_url!==null||r.links.maps_url!==null))throw Error('review_shape');
   const groups=[['all','Tüm iller'],...Object.entries(provinces)];
   for(const [key,label] of groups){const opt=node('option',label);opt.value=key;select.append(opt)}
   for(const [key,label] of [['','Tüm kategoriler'],...[...new Set(rows.map(r=>r.category))].sort((a,b)=>a.localeCompare(b,'tr')).map(v=>[v,v])]){const opt=node('option',label);opt.value=key;category.append(opt)}
   select.setAttribute('aria-label','İl');category.setAttribute('aria-label','Kategori');query.type='search';query.placeholder='Mekân ara';query.setAttribute('aria-label','Mekân ara');only.type='button';only.setAttribute('aria-pressed','false');controls.append(select,category,query,only);
   const choose=()=>{current=rows.filter(r=>select.value==='all'||r.province_code===select.value);descriptors=[{path:'review'}];page=0;render()};
   select.onchange=choose;category.onchange=render;query.oninput=render;only.onclick=()=>{onlyFavorites=!onlyFavorites;only.setAttribute('aria-pressed',String(onlyFavorites));only.textContent=onlyFavorites?'Tüm mekânlar':'Favoriler';render()};
   const banner=node('p','YAYIN DIŞI · Aday koordinatlar yalnız inceleme içindir; yol tarifi ve giriş onayı yok. Favoriler yalnız açık oturumda tutulur.','notice');main.insertBefore(banner,status);choose();return;
  }
  reader=await AtlasReader.open(pin.content);
  if(favorites){await renderFavorites();window.addEventListener('storage',e=>{if(e.key===KEY)renderFavorites()});return}
  const groups=new Map();for(const d of reader.manifest.parts){const k=d.province_code+':'+d.type;if(!groups.has(k))groups.set(k,[]);groups.get(k).push(d)}
  for(const k of groups.keys()){const [p,t]=k.split(':');const option=node('option','İl '+p+' · '+labels[t]);option.value=k;select.append(option)}
  select.setAttribute('aria-label','İl ve kategori');query.type='search';query.placeholder='Bu sayfada mekân ara';query.setAttribute('aria-label','Mekân ara');controls.append(select,query,prev,next);
  const choose=()=>{descriptors=groups.get(select.value)||[];page=0;load()};select.onchange=choose;query.oninput=()=>{if(current.length)render()};prev.onclick=()=>{if(page>0){page--;load()}};next.onclick=()=>{if(page<descriptors.length-1){page++;load()}};choose();
 }catch{status.textContent='Onaylı gerçek veri paketi doğrulanamadı. Hiçbir mekân gösterilmiyor.'}
})();
})();
