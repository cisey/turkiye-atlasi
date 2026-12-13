/* Versioned, synthetic-only bookmarks. Snapshots are not verified current records. */
(() => {
'use strict';
const KEY='turkiye-atlasi:synthetic-favorites:v1', FORMAT='atlas-synthetic-favorites-v1', MAX=500;
const BACKUP=KEY+':corrupt-backup';
const TYPES={gezi:'Gezi',lezzet:'Lezzet',akaryakit:'Akaryakıt',sarj:'Şarj'}, PROVINCES={'41':'Kocaeli','54':'Sakarya'};
const validText=(v)=>typeof v==='string'&&v.length>0&&v.length<=512&&!/[\u0000-\u001f\u007f]/u.test(v);
const exact=(v,fields)=>v!==null&&typeof v==='object'&&!Array.isArray(v)&&Object.keys(v).sort().join('|')===fields.slice().sort().join('|');
function valid(item){
 return exact(item,['id','type','province_code','name','district_name','release'])&&Object.hasOwn(TYPES,item.type)&&Object.hasOwn(PROVINCES,item.province_code)&&
 typeof item.id==='string'&&new RegExp('^synthetic:'+item.type+':[a-f0-9]{24}$').test(item.id)&&
 validText(item.name)&&item.name.startsWith('Sentetik ')&&(item.district_name===null||validText(item.district_name))&&
 typeof item.release==='string'&&/^[a-f0-9]{64}$/.test(item.release);
}
function read(){
 let raw;
 try{raw=localStorage.getItem(KEY)}catch{return {status:'unavailable',items:[]}}
 if(raw===null)return {status:'ok',items:[]};
 try{
  if(raw.length>1024*1024)throw Error('size');
  const data=JSON.parse(raw);
  if(!exact(data,['format','items'])||data.format!==FORMAT||!Array.isArray(data.items)||data.items.length>MAX)throw Error('schema');
  const counts=new Map();for(const item of data.items)if(valid(item))counts.set(item.id,(counts.get(item.id)||0)+1);
  const items=data.items.filter(item=>valid(item)&&counts.get(item.id)===1);
  return {status:items.length===data.items.length?'ok':'partial',items};
 }catch{return {status:'corrupt',items:[]}}
}
function notify(){window.dispatchEvent(new Event('atlas-favorites-change'))}
function write(items){
 try{localStorage.setItem(KEY,JSON.stringify({format:FORMAT,items}));notify();return {status:'ok',items}}
 catch{return {status:'write_failed',items:read().items}}
}
function matches(item,row,release){
 return valid(item)&&row?.synthetic===true&&row.publication_approved===false&&item.release===release&&['id','name','type','province_code','district_name'].every(k=>item[k]===row[k]);
}
async function mutate(action){
 try{
  if(navigator.locks?.request)return await navigator.locks.request(KEY,{mode:'exclusive'},action);
  // Legacy/file contexts: best effort only, not a cross-tab lock.
  return action();
 }catch{return {status:'write_failed',items:read().items}}
}
function toggle(row,release){return mutate(()=>{

 const current=read();if(current.status!=='ok')return current;
 if(row.synthetic!==true||row.publication_approved!==false)return {status:'invalid',items:current.items};
 const item={id:row.id,type:row.type,province_code:row.province_code,name:row.name,district_name:row.district_name,release};
 if(!valid(item))return {status:'invalid',items:current.items};
 const exists=current.items.some(x=>x.id===item.id);
 if(exists&&!current.items.some(x=>matches(x,row,release)))return {status:'identity_changed',items:current.items};
 if(!exists&&current.items.length>=MAX)return {status:'limit',items:current.items};
 return write(exists?current.items.filter(x=>x.id!==item.id):[...current.items,item]);
})}
function remove(id){return mutate(()=>{
 const current=read();if(current.status!=='ok')return current;
 return write(current.items.filter(x=>x.id!==id));
})}
function resetCorrupt(){return mutate(()=>{
 const current=read();if(!['corrupt','partial'].includes(current.status))return current;
 try{
  const raw=localStorage.getItem(KEY),old=localStorage.getItem(BACKUP);
  if(old!==null&&old!==raw)return {status:'backup_exists',items:current.items};
  localStorage.setItem(BACKUP,raw);
  if(localStorage.getItem(BACKUP)!==raw||localStorage.getItem(KEY)!==raw)return {status:'write_failed',items:current.items};
  return write(current.items);
 }catch{return {status:'write_failed',items:current.items}}
})}
const messages={partial:'Bazı favoriler okunamadı. Geçerli kayıtlar gösteriliyor; onarım öncesi ham liste korunuyor.',backup_exists:'Önceki onarım yedeği mevcut; üzerine yazılmadı. Yeni onarım durduruldu.',identity_changed:'Favorinin sürümü veya kimlik bilgisi değişmiş. Önce eski favoriyi inceleyip çıkar; yeni kaydı açıkça ekle.',unavailable:'Tarayıcı yerel kayda izin vermiyor. Favoriler kaydedilemez.',corrupt:'Favori dosyası okunamadı. Eski veri korunuyor; onarım ham listeyi yedekler.',write_failed:'Değişiklik kaydedilemedi. Önceki liste korunuyor.',limit:'En fazla 500 örnek favori kaydedilebilir.',invalid:'Bu kayıt örnek favori şemasına uygun değil.'};
function message(status){return messages[status]||''}
function node(tag,text,cls){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e}
function renderPanel(){
 const panel=document.getElementById('favorites-list');if(!panel)return;
 const status=document.getElementById('favorites-status'),count=document.getElementById('favorites-count'),reset=document.getElementById('favorites-reset');
 const current=read();panel.replaceChildren();count.textContent=['ok','partial'].includes(current.status)?current.items.length+' kayıt':'—';reset.hidden=!['corrupt','partial'].includes(current.status);reset.textContent='Yedekle ve onar';
 status.textContent=message(current.status)||(current.items.length?'Kaydedilmiş örnek adlar; güncel konum veya rota doğrulaması değildir.':'Henüz favorin yok. Keşfet ekranından kayıt ekleyebilirsin.');
 for(const item of current.items){
  const card=node('article',undefined,'favorite-card');card.dataset.favoriteId=item.id;
  card.append(node('small',TYPES[item.type]+' · '+PROVINCES[item.province_code]+' · '+(item.district_name??'İlçe bilinmiyor'),'explore-meta'),node('h2',item.name));
  const actions=node('div',undefined,'favorite-actions'),open=node('a','Keşifte aç','favorite-open');
  const params=new URLSearchParams({il:item.province_code,tur:item.type,favori:item.id});
  if(globalThis.ATLAS_PREVIEW_BYTES){
   open.href='#explore-cards';open.addEventListener('click',e=>{e.preventDefault();window.dispatchEvent(new CustomEvent('atlas-favorite-open',{detail:item}))});
  }else open.href='./kesfet.html?'+params.toString();
  const del=node('button','Favoriden çıkar','favorite-remove');del.type='button';del.addEventListener('click',async()=>{const result=await remove(item.id);if(result.status!=='ok')status.textContent=message(result.status)});
  actions.append(open,del);card.append(actions);panel.append(card);
 }
}
window.addEventListener('storage',e=>{if(e.key===KEY||e.key===null)notify()});
window.addEventListener('atlas-favorites-change',renderPanel);
const reset=document.getElementById('favorites-reset');
if(reset)reset.addEventListener('click',async()=>{if(confirm('Ham liste yedeklensin ve yalnız geçerli favoriler korunsun mu?')){const result=await resetCorrupt();if(result.status!=='ok')document.getElementById('favorites-status').textContent=message(result.status)}});
globalThis.AtlasFavorites=Object.freeze({read,toggle,remove,message,renderPanel,matches});
renderPanel();
})();
