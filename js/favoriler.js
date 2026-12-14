/* Versioned, synthetic-only bookmarks. Snapshots are not verified current records. */
(() => {
'use strict';
const OLD_KEY='turkiye-atlasi:synthetic-favorites:v1', OLD_FORMAT='atlas-synthetic-favorites-v1', MAX=500;
const V3=new URLSearchParams(location.search).get('veri')==='v3'&&!globalThis.ATLAS_PREVIEW_BYTES;
const V2=!V3&&document.documentElement.dataset.identityVersion==='2';
const KEY=V3?'turkiye-atlasi:synthetic-scale-favorites:v1':V2?'turkiye-atlasi:synthetic-favorites:v2':OLD_KEY, FORMAT=V3?'atlas-synthetic-scale-favorites-v1':V2?'atlas-synthetic-favorites-v2':OLD_FORMAT;
const BACKUP=KEY+':corrupt-backup';
const BACKUPS=[BACKUP,BACKUP+':2',BACKUP+':3'];
const TYPES={gezi:'Gezi',lezzet:'Lezzet',akaryakit:'Akaryakıt',sarj:'Şarj'}, PROVINCES={'41':'Kocaeli','54':'Sakarya'};
const validText=(v)=>typeof v==='string'&&v.length>0&&v.length<=512&&!/[\u0000-\u001f\u007f]/u.test(v);
const exact=(v,fields)=>v!==null&&typeof v==='object'&&!Array.isArray(v)&&Object.keys(v).length===fields.length&&fields.every(k=>Object.hasOwn(v,k));
function valid(item,version2=V2){
 return exact(item,['id','type','province_code','name','district_name','release'])&&Object.hasOwn(TYPES,item.type)&&
 (V3?typeof item.province_code==='string'&&/^(0[1-9]|[1-7][0-9]|8[01])$/.test(item.province_code):Object.hasOwn(PROVINCES,item.province_code))&&
 typeof item.id==='string'&&((V3||version2)?/^synthetic:place:[a-f0-9]{32}$/.test(item.id):new RegExp('^synthetic:'+item.type+':[a-f0-9]{24}$').test(item.id))&&
 validText(item.name)&&item.name.startsWith('Sentetik ')&&
 (V3?typeof item.district_name==='string'&&new RegExp('^demo-'+item.province_code+'-[1-4]$').test(item.district_name):item.district_name===null||validText(item.district_name))&&
 typeof item.release==='string'&&/^[a-f0-9]{64}$/.test(item.release);
}
function read(){
 try{return parseSaved(localStorage.getItem(KEY))}catch{return {status:'unavailable',items:[]}}
}
function parseSaved(raw,version2=V2){
 if(raw===null)return {status:'ok',items:[]};
 try{
  if(raw.length>1024*1024)throw Error('size');
  const data=JSON.parse(raw);
  if(!exact(data,['format','items'])||data.format!==(V3?FORMAT:version2?'atlas-synthetic-favorites-v2':OLD_FORMAT)||!Array.isArray(data.items)||data.items.length>MAX)throw Error('schema');
  const counts=new Map();for(const item of data.items)if(valid(item,version2))counts.set(item.id,(counts.get(item.id)||0)+1);
  const items=data.items.filter(item=>valid(item,version2)&&counts.get(item.id)===1);
  return {status:items.length===data.items.length?'ok':'partial',items};
 }catch{return {status:'corrupt',items:[]}}
}
function notify(){window.dispatchEvent(new Event('atlas-favorites-change'))}
function write(items){
 try{localStorage.setItem(KEY,JSON.stringify({format:FORMAT,items}));notify();return {status:'ok',items}}
 catch{return {status:'write_failed',items:read().items}}
}
function matches(item,row,release){
 return valid(item)&&row?.synthetic===true&&row.publication_approved===false&&typeof release==='string'&&/^[a-f0-9]{64}$/.test(release)&&
 // V1 source-derived IDs remain release-bound. V2 permanent IDs survive
 // unrelated releases, but only with identical saved metadata on a verified row.
 (V2||item.release===release)&&['id','name','type','province_code','district_name'].every(k=>item[k]===(V3&&k==='district_name'?row.district_id:row[k]));
}
async function mutate(action){
 try{
  if(navigator.locks?.request)return await navigator.locks.request(KEY,{mode:'exclusive'},action);
  if(V3)return {status:'migration_lock_unavailable',items:read().items};
  // Legacy/file contexts: best effort only, not a cross-tab lock.
  return action();
 }catch{return {status:'write_failed',items:read().items}}
}
function toggle(row,release){return mutate(()=>{

 const current=read();if(current.status!=='ok')return current;
 if(row.synthetic!==true||row.publication_approved!==false)return {status:'invalid',items:current.items};
 const item={id:row.id,type:row.type,province_code:row.province_code,name:row.name,district_name:V3?row.district_id:row.district_name,release};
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
// Explicit all-or-nothing migration; mapping and targets verified by AtlasPreviewData.
function migrationSnapshot(){
 try{
  if(!V2||localStorage.getItem(KEY)!==null)return {raw:null,status:'migration_initialized',items:[]};
  const raw=localStorage.getItem(OLD_KEY);
  return {raw,...parseSaved(raw,false)};
 }catch{return {raw:null,status:'unavailable',items:[]}}
}
function migrate(expected,items){
 if(!V2)return Promise.resolve({status:'invalid',items:read().items});
 if(!navigator.locks?.request)return Promise.resolve({status:'migration_lock_unavailable',items:read().items});
 // Always acquire v1 then v2. Old cooperating writers only lock v1.
 return navigator.locks.request(OLD_KEY,{mode:'exclusive'},()=>mutate(()=>{
 const current=read();
 try{
  const source=parseSaved(expected,false);
  if(typeof expected!=='string'||localStorage.getItem(OLD_KEY)!==expected||localStorage.getItem(KEY)!==null||
     source.status!=='ok'||!source.items.length||!Array.isArray(items)||
     items.length!==source.items.length||items.length>MAX||!items.every(x=>valid(x,true))||
     new Set(items.map(x=>x.id)).size!==items.length)return {status:'migration_conflict',items:current.items};
  const slots=BACKUPS.map(key=>({key,raw:localStorage.getItem(key)}));
  const slot=slots.find(s=>s.raw===expected)||slots.find(s=>s.raw===null);
  if(!slot)return {status:'backup_exists',items:current.items};
  if(slot.raw===null)localStorage.setItem(slot.key,expected);
  if(localStorage.getItem(slot.key)!==expected||localStorage.getItem(OLD_KEY)!==expected||localStorage.getItem(KEY)!==null)return {status:'write_failed',items:current.items};
  // Copy only: never write or delete the v1 list.
  return write(items);
 }catch{return {status:'write_failed',items:current.items}}
 })).catch(()=>({status:'write_failed',items:read().items}));
}
function resetCorrupt(){return mutate(()=>{
 const current=read();if(!['corrupt','partial'].includes(current.status))return current;
 try{
  const raw=localStorage.getItem(KEY);
  if(raw===null)return {status:'write_failed',items:current.items};
  const slots=BACKUPS.map(key=>({key,raw:localStorage.getItem(key)}));
  const slot=slots.find(s=>s.raw===raw)||slots.find(s=>s.raw===null);
  if(!slot)return {status:'backup_exists',items:current.items};
  if(slot.raw===null)localStorage.setItem(slot.key,raw);
  if(localStorage.getItem(slot.key)!==raw||localStorage.getItem(KEY)!==raw)return {status:'write_failed',items:current.items};
  return write(current.items);
 }catch{return {status:'write_failed',items:current.items}}
})}
const messages={migration_lock_unavailable:'Bu tarayıcı güvenli sekme kilidini desteklemiyor. Favoriler aktarılmadı; eski liste korunuyor.',migration_conflict:'Favori listesi değişti veya kimlik çakışması var. Eski liste korunuyor; yeniden incele.',partial:'Bazı favoriler okunamadı. Geçerli kayıtlar gösteriliyor; onarım öncesi ham liste korunuyor.',backup_exists:'Üç yedek yuvası dolu. Yedeklerden birini indirip açık onayla silerek yer açabilirsin. Ham liste korunuyor.',identity_changed:'Favorinin sürümü veya kimlik bilgisi değişmiş. Önce eski favoriyi inceleyip çıkar; yeni kaydı açıkça ekle.',unavailable:'Tarayıcı yerel kayda izin vermiyor. Favoriler kaydedilemez.',corrupt:'Favori dosyası okunamadı. Eski veri korunuyor; onarım ham listeyi yedekler.',write_failed:'Değişiklik kaydedilemedi. Önceki liste korunuyor.',limit:'En fazla 500 örnek favori kaydedilebilir.',invalid:'Bu kayıt örnek favori şemasına uygun değil.'};
function message(status){return messages[status]||''}
function node(tag,text,cls){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e}
// Backup data is local only. Never overwrite an earlier distinct repair or auto-delete it.
function downloadRaw(raw,name){
 const url=URL.createObjectURL(new Blob([raw],{type:'application/octet-stream'}));
 const a=node('a','');a.href=url;a.download=name;document.body.append(a);
 a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),60000);
}
function deleteBackup(key,expected){return mutate(()=>{
 try{
  if(!BACKUPS.includes(key)||localStorage.getItem(key)!==expected)return {status:'write_failed',items:read().items};
  localStorage.removeItem(key);
  if(localStorage.getItem(key)!==null)return {status:'write_failed',items:read().items};
  notify();return {status:'ok',items:read().items};
 }catch{return {status:'write_failed',items:read().items}}
})}
function renderBackups(reset,current,status){
 let panel=document.getElementById('favorites-backups');
 if(!panel){panel=node('div');panel.id='favorites-backups';reset.after(panel)}
 panel.replaceChildren();panel.hidden=true;
 try{
  const slots=BACKUPS.map((key,i)=>({key,number:i+1,raw:localStorage.getItem(key)})).filter(s=>s.raw!==null);
  if(!slots.length&&!['corrupt','partial'].includes(current.status))return;
  panel.hidden=false;panel.append(node('h3','Yerel onarım yedekleri'),node('p','Yedekler yalnız cihazında saklanır. İndirme tamamlandığını kontrol etmeden yedeği silme.','explore-meta'));
  if(['corrupt','partial'].includes(current.status)){
   const raw=localStorage.getItem(KEY),exportRaw=node('button','Mevcut ham listeyi indir','favorite-open');exportRaw.type='button';exportRaw.id='favorites-export-raw';
   exportRaw.addEventListener('click',()=>{if(raw!==null)downloadRaw(raw,'turkiye-atlasi-favoriler-ham.txt')});
   panel.append(exportRaw);
  }
  for(const slot of slots){
   const line=node('div',undefined,'favorite-actions');line.append(node('span','Yedek '+slot.number+' · '+slot.raw.length+' karakter'));
   const save=node('button','İndir','favorite-open');save.type='button';save.dataset.backupExport=String(slot.number);save.setAttribute('aria-label','Yedek '+slot.number+' indir');
   save.addEventListener('click',()=>downloadRaw(slot.raw,'turkiye-atlasi-favoriler-yedek-'+slot.number+'.txt'));
   const del=node('button','Yedeği sil','favorite-remove');del.type='button';del.dataset.backupDelete=String(slot.number);
   del.addEventListener('click',async()=>{if(!confirm('Yedek '+slot.number+' kalıcı olarak silinsin mi? Yedeği indirdiğinden emin ol.'))return;const result=await deleteBackup(slot.key,slot.raw);if(result.status!=='ok')status.textContent=message(result.status)});
   line.append(save,del);panel.append(line);
  }
 }catch{panel.hidden=true}
}
function renderPanel(){
 const panel=document.getElementById('favorites-list');if(!panel)return;
 const status=document.getElementById('favorites-status'),count=document.getElementById('favorites-count'),reset=document.getElementById('favorites-reset');
 const current=read();panel.replaceChildren();count.textContent=['ok','partial'].includes(current.status)?current.items.length+' kayıt':'—';reset.hidden=!['corrupt','partial'].includes(current.status);reset.textContent='Yedekle ve onar';
 status.textContent=message(current.status)||(current.items.length?'Kaydedilmiş örnek adlar; güncel konum veya rota doğrulaması değildir.':'Henüz favorin yok. Keşfet ekranından kayıt ekleyebilirsin.');
 renderBackups(reset,current,status);
 for(const item of current.items){
  const card=node('article',undefined,'favorite-card');card.dataset.favoriteId=item.id;
  card.append(node('small',TYPES[item.type]+' · '+(PROVINCES[item.province_code]||'İl '+item.province_code)+' · '+(item.district_name??'İlçe bilinmiyor'),'explore-meta'),node('h2',item.name));
  const actions=node('div',undefined,'favorite-actions'),open=node('a','Keşifte aç','favorite-open');
  const params=new URLSearchParams({il:item.province_code,tur:item.type,favori:item.id});if(V3)params.set('veri','v3');
  if(globalThis.ATLAS_PREVIEW_BYTES){
   open.href='#explore-cards';open.addEventListener('click',e=>{e.preventDefault();window.dispatchEvent(new CustomEvent('atlas-favorite-open',{detail:item}))});
  }else open.href='./kesfet.html?'+params.toString();
  const del=node('button','Favoriden çıkar','favorite-remove');del.type='button';del.addEventListener('click',async()=>{const result=await remove(item.id);if(result.status!=='ok')status.textContent=message(result.status)});
  actions.append(open,del);card.append(actions);panel.append(card);
 }
}
window.addEventListener('storage',e=>{if(e.key===KEY||(V2&&e.key===OLD_KEY)||BACKUPS.includes(e.key)||e.key===null)notify()});
window.addEventListener('atlas-favorites-change',renderPanel);
const reset=document.getElementById('favorites-reset');
if(reset)reset.addEventListener('click',async()=>{if(confirm('Ham liste yedeklensin ve yalnız geçerli favoriler korunsun mu?')){const result=await resetCorrupt();if(result.status!=='ok')document.getElementById('favorites-status').textContent=message(result.status)}});
globalThis.AtlasFavorites=Object.freeze({read,toggle,remove,message,renderPanel,matches,migrationSnapshot,migrate,version:V3?3:V2?2:1});
renderPanel();
if(V3)for(const a of document.querySelectorAll('nav a'))if(['./kesfet.html','./yolculuk.html','./favoriler.html'].includes(a.getAttribute('href')))a.href=a.getAttribute('href')+'?veri=v3';
if(document.getElementById('favorites-list')&&!globalThis.ATLAS_PREVIEW_BYTES){
 const a=node('a',V3?'Eski örnek favorilere dön':'V3 örnek favorilerini aç','favorite-open');a.href=V3?'./favoriler.html':'./favoriler.html?veri=v3';
 document.getElementById('favorites-status').before(a);
}
})();
).test(item.district_name):item.district_name===null||validText(item.district_name))&&
 typeof item.release==='string'&&/^[a-f0-9]{64}$/.test(item.release);
}
function read(){
 try{return parseSaved(localStorage.getItem(KEY))}catch{return {status:'unavailable',items:[]}}
}
function parseSaved(raw,version2=V2){
 if(raw===null)return {status:'ok',items:[]};
 try{
  if(raw.length>1024*1024)throw Error('size');
  const data=JSON.parse(raw);
  if(!exact(data,['format','items'])||data.format!==(version2?'atlas-synthetic-favorites-v2':OLD_FORMAT)||!Array.isArray(data.items)||data.items.length>MAX)throw Error('schema');
  const counts=new Map();for(const item of data.items)if(valid(item,version2))counts.set(item.id,(counts.get(item.id)||0)+1);
  const items=data.items.filter(item=>valid(item,version2)&&counts.get(item.id)===1);
  return {status:items.length===data.items.length?'ok':'partial',items};
 }catch{return {status:'corrupt',items:[]}}
}
function notify(){window.dispatchEvent(new Event('atlas-favorites-change'))}
function write(items){
 try{localStorage.setItem(KEY,JSON.stringify({format:FORMAT,items}));notify();return {status:'ok',items}}
 catch{return {status:'write_failed',items:read().items}}
}
function matches(item,row,release){
 return valid(item)&&row?.synthetic===true&&row.publication_approved===false&&typeof release==='string'&&/^[a-f0-9]{64}$/.test(release)&&
 // V1 source-derived IDs remain release-bound. V2 permanent IDs survive
 // unrelated releases, but only with identical saved metadata on a verified row.
 (V2||item.release===release)&&['id','name','type','province_code','district_name'].every(k=>item[k]===row[k]);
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
// Explicit all-or-nothing migration; mapping and targets verified by AtlasPreviewData.
function migrationSnapshot(){
 try{
  if(!V2||localStorage.getItem(KEY)!==null)return {raw:null,status:'migration_initialized',items:[]};
  const raw=localStorage.getItem(OLD_KEY);
  return {raw,...parseSaved(raw,false)};
 }catch{return {raw:null,status:'unavailable',items:[]}}
}
function migrate(expected,items){
 if(!V2)return Promise.resolve({status:'invalid',items:read().items});
 if(!navigator.locks?.request)return Promise.resolve({status:'migration_lock_unavailable',items:read().items});
 // Always acquire v1 then v2. Old cooperating writers only lock v1.
 return navigator.locks.request(OLD_KEY,{mode:'exclusive'},()=>mutate(()=>{
 const current=read();
 try{
  const source=parseSaved(expected,false);
  if(typeof expected!=='string'||localStorage.getItem(OLD_KEY)!==expected||localStorage.getItem(KEY)!==null||
     source.status!=='ok'||!source.items.length||!Array.isArray(items)||
     items.length!==source.items.length||items.length>MAX||!items.every(x=>valid(x,true))||
     new Set(items.map(x=>x.id)).size!==items.length)return {status:'migration_conflict',items:current.items};
  const slots=BACKUPS.map(key=>({key,raw:localStorage.getItem(key)}));
  const slot=slots.find(s=>s.raw===expected)||slots.find(s=>s.raw===null);
  if(!slot)return {status:'backup_exists',items:current.items};
  if(slot.raw===null)localStorage.setItem(slot.key,expected);
  if(localStorage.getItem(slot.key)!==expected||localStorage.getItem(OLD_KEY)!==expected||localStorage.getItem(KEY)!==null)return {status:'write_failed',items:current.items};
  // Copy only: never write or delete the v1 list.
  return write(items);
 }catch{return {status:'write_failed',items:current.items}}
 })).catch(()=>({status:'write_failed',items:read().items}));
}
function resetCorrupt(){return mutate(()=>{
 const current=read();if(!['corrupt','partial'].includes(current.status))return current;
 try{
  const raw=localStorage.getItem(KEY);
  if(raw===null)return {status:'write_failed',items:current.items};
  const slots=BACKUPS.map(key=>({key,raw:localStorage.getItem(key)}));
  const slot=slots.find(s=>s.raw===raw)||slots.find(s=>s.raw===null);
  if(!slot)return {status:'backup_exists',items:current.items};
  if(slot.raw===null)localStorage.setItem(slot.key,raw);
  if(localStorage.getItem(slot.key)!==raw||localStorage.getItem(KEY)!==raw)return {status:'write_failed',items:current.items};
  return write(current.items);
 }catch{return {status:'write_failed',items:current.items}}
})}
const messages={migration_lock_unavailable:'Bu tarayıcı güvenli sekme kilidini desteklemiyor. Favoriler aktarılmadı; eski liste korunuyor.',migration_conflict:'Favori listesi değişti veya kimlik çakışması var. Eski liste korunuyor; yeniden incele.',partial:'Bazı favoriler okunamadı. Geçerli kayıtlar gösteriliyor; onarım öncesi ham liste korunuyor.',backup_exists:'Üç yedek yuvası dolu. Yedeklerden birini indirip açık onayla silerek yer açabilirsin. Ham liste korunuyor.',identity_changed:'Favorinin sürümü veya kimlik bilgisi değişmiş. Önce eski favoriyi inceleyip çıkar; yeni kaydı açıkça ekle.',unavailable:'Tarayıcı yerel kayda izin vermiyor. Favoriler kaydedilemez.',corrupt:'Favori dosyası okunamadı. Eski veri korunuyor; onarım ham listeyi yedekler.',write_failed:'Değişiklik kaydedilemedi. Önceki liste korunuyor.',limit:'En fazla 500 örnek favori kaydedilebilir.',invalid:'Bu kayıt örnek favori şemasına uygun değil.'};
function message(status){return messages[status]||''}
function node(tag,text,cls){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e}
// Backup data is local only. Never overwrite an earlier distinct repair or auto-delete it.
function downloadRaw(raw,name){
 const url=URL.createObjectURL(new Blob([raw],{type:'application/octet-stream'}));
 const a=node('a','');a.href=url;a.download=name;document.body.append(a);
 a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),60000);
}
function deleteBackup(key,expected){return mutate(()=>{
 try{
  if(!BACKUPS.includes(key)||localStorage.getItem(key)!==expected)return {status:'write_failed',items:read().items};
  localStorage.removeItem(key);
  if(localStorage.getItem(key)!==null)return {status:'write_failed',items:read().items};
  notify();return {status:'ok',items:read().items};
 }catch{return {status:'write_failed',items:read().items}}
})}
function renderBackups(reset,current,status){
 let panel=document.getElementById('favorites-backups');
 if(!panel){panel=node('div');panel.id='favorites-backups';reset.after(panel)}
 panel.replaceChildren();panel.hidden=true;
 try{
  const slots=BACKUPS.map((key,i)=>({key,number:i+1,raw:localStorage.getItem(key)})).filter(s=>s.raw!==null);
  if(!slots.length&&!['corrupt','partial'].includes(current.status))return;
  panel.hidden=false;panel.append(node('h3','Yerel onarım yedekleri'),node('p','Yedekler yalnız cihazında saklanır. İndirme tamamlandığını kontrol etmeden yedeği silme.','explore-meta'));
  if(['corrupt','partial'].includes(current.status)){
   const raw=localStorage.getItem(KEY),exportRaw=node('button','Mevcut ham listeyi indir','favorite-open');exportRaw.type='button';exportRaw.id='favorites-export-raw';
   exportRaw.addEventListener('click',()=>{if(raw!==null)downloadRaw(raw,'turkiye-atlasi-favoriler-ham.txt')});
   panel.append(exportRaw);
  }
  for(const slot of slots){
   const line=node('div',undefined,'favorite-actions');line.append(node('span','Yedek '+slot.number+' · '+slot.raw.length+' karakter'));
   const save=node('button','İndir','favorite-open');save.type='button';save.dataset.backupExport=String(slot.number);save.setAttribute('aria-label','Yedek '+slot.number+' indir');
   save.addEventListener('click',()=>downloadRaw(slot.raw,'turkiye-atlasi-favoriler-yedek-'+slot.number+'.txt'));
   const del=node('button','Yedeği sil','favorite-remove');del.type='button';del.dataset.backupDelete=String(slot.number);
   del.addEventListener('click',async()=>{if(!confirm('Yedek '+slot.number+' kalıcı olarak silinsin mi? Yedeği indirdiğinden emin ol.'))return;const result=await deleteBackup(slot.key,slot.raw);if(result.status!=='ok')status.textContent=message(result.status)});
   line.append(save,del);panel.append(line);
  }
 }catch{panel.hidden=true}
}
function renderPanel(){
 const panel=document.getElementById('favorites-list');if(!panel)return;
 const status=document.getElementById('favorites-status'),count=document.getElementById('favorites-count'),reset=document.getElementById('favorites-reset');
 const current=read();panel.replaceChildren();count.textContent=['ok','partial'].includes(current.status)?current.items.length+' kayıt':'—';reset.hidden=!['corrupt','partial'].includes(current.status);reset.textContent='Yedekle ve onar';
 status.textContent=message(current.status)||(current.items.length?'Kaydedilmiş örnek adlar; güncel konum veya rota doğrulaması değildir.':'Henüz favorin yok. Keşfet ekranından kayıt ekleyebilirsin.');
 renderBackups(reset,current,status);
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
window.addEventListener('storage',e=>{if(e.key===KEY||(V2&&e.key===OLD_KEY)||BACKUPS.includes(e.key)||e.key===null)notify()});
window.addEventListener('atlas-favorites-change',renderPanel);
const reset=document.getElementById('favorites-reset');
if(reset)reset.addEventListener('click',async()=>{if(confirm('Ham liste yedeklensin ve yalnız geçerli favoriler korunsun mu?')){const result=await resetCorrupt();if(result.status!=='ok')document.getElementById('favorites-status').textContent=message(result.status)}});
globalThis.AtlasFavorites=Object.freeze({read,toggle,remove,message,renderPanel,matches,migrationSnapshot,migrate,version:V2?2:1});
renderPanel();
})();
