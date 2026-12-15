/* Isolated integrated synthetic preview. Never reads or writes V1/V2 keys. */
(() => {
'use strict';
const KEY='turkiye-atlasi:synthetic-bundle-favorites:v1',FORMAT='atlas-synthetic-bundle-favorites-v1';
const $=id=>document.getElementById(id),check=(ok,code)=>{if(!ok)throw Error(code)};
const el=(tag,text)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n};
const exact=(x,keys)=>x&&typeof x==='object'&&!Array.isArray(x)&&Object.keys(x).length===keys.length&&keys.every(k=>Object.hasOwn(x,k));
const fields=['id','name','type','province_code','district_id','lat','lon','release'];
const hex=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x),idOK=x=>typeof x==='string'&&/^synthetic:place:[a-f0-9]{32}$/.test(x);
const valid=x=>exact(x,fields)&&idOK(x.id)&&typeof x.name==='string'&&x.name.startsWith('Sentetik ')&&[...x.name].length<=512&&!/\p{C}/u.test(x.name)&&['gezi','lezzet','akaryakit','sarj'].includes(x.type)&&typeof x.province_code==='string'&&/^(0[1-9]|[1-7][0-9]|8[01])$/.test(x.province_code)&&typeof x.district_id==='string'&&new RegExp('^demo-'+x.province_code+'-[1-4]$').test(x.district_id)&&Number.isFinite(x.lat)&&x.lat>=35&&x.lat<=43&&Number.isFinite(x.lon)&&x.lon>=25&&x.lon<=46&&hex(x.release);
const pins=globalThis.ATLAS_BUNDLE_FIXTURE;
const snap=row=>Object.freeze({id:row.id,name:row.name,type:row.type,province_code:row.province_code,district_id:row.district_id,lat:row.lat,lon:row.lon,release:pins.expectedDataRelease});
const same=(a,b)=>fields.filter(k=>k!=='release').every(k=>a[k]===b[k]);
const describe=x=>x.name+' · '+x.type+' · '+x.province_code+' / '+x.district_id+' · '+x.lat+', '+x.lon;
let discovery=null,life=null,cursor=null,queryEpoch=0,selection=0,reviewEpoch=0,ac=null,reviewController=null;
let busy=false,queryBusy=false,done=true;
function message(s,state){$('status').textContent=s;$('status').dataset.status=state}
function button(text,action,id){const b=el('button',text);b.type='button';if(id)b.id=id;b.addEventListener('click',action);return b}
function read(){
 const raw=localStorage.getItem(KEY);
 if(raw===null)return {raw,items:[]};
 check(raw.length<=256*1024,'favorite_budget');
 const doc=AtlasScaleReader.parseJSON(raw);
 check(exact(doc,['format','items'])&&doc.format===FORMAT&&Array.isArray(doc.items)&&doc.items.length<=500,'favorite_schema');
 const ids=new Set();for(const item of doc.items){check(valid(item)&&!ids.has(item.id),'favorite_schema');ids.add(item.id)}
 return {raw,items:doc.items};
}
function controls(){ $('search').disabled=!discovery||!life;$('next').disabled=queryBusy||done||!cursor }
function clearReview(){reviewEpoch++;reviewController?.abort();reviewController=null;$('review').hidden=true;$('review').replaceChildren()}
function clearDetail(){selection++;$('detail').hidden=true;$('detail').replaceChildren()}
function renderFavorites(){
 clearReview();$('favorites').replaceChildren();
 try{
  for(const item of read().items){
   const card=el('article');card.dataset.id=item.id;card.append(el('p',describe(item)),el('small','Kaydedilen sürüm: '+item.release.slice(0,12)));
   const b=button('Favoriyi incele',()=>inspectFavorite(item.id));b.disabled=!life||busy;card.append(el('div'),b);$('favorites').append(card);
  }
 }catch(e){message('Favori listesi okunamadı; ham kayıt korunuyor.','error')}
}
async function mutate(expected,fn){
 check(navigator.locks?.request,'favorite_lock_unavailable');
 return navigator.locks.request(KEY,{mode:'exclusive'},()=>{
  const current=read();check(current.raw===expected,'favorite_conflict');
  const next=fn(current.items);check(next.length<=500&&next.every(valid)&&new Set(next.map(x=>x.id)).size===next.length,'favorite_schema');
  const raw=JSON.stringify({format:FORMAT,items:next});check(raw.length<=256*1024,'favorite_budget');
  localStorage.setItem(KEY,raw);
 });
}
async function verifyCandidate(candidate,signal){
 const hit=await discovery.resolve(candidate,signal),fresh=await life.resolve(candidate.id,signal);
 check(fresh.status==='active'&&same(snap(hit.record),snap(fresh.record)),'bundle_candidate_mismatch');
 return snap(fresh.record);
}
async function inspectCandidate(candidate){
 clearDetail();const ticket=selection,run=queryEpoch,signal=ac?.signal;
 $('detail').hidden=false;$('detail').append(el('p','Kayıt doğrulanıyor…'));$('detail').dataset.status='loading';
 try{
  const item=await verifyCandidate(candidate,signal);
  if(ticket!==selection||run!==queryEpoch)return;
  $('detail').replaceChildren(el('h2',item.name),el('p',describe(item)));
  $('detail').dataset.status='verified';
  $('detail').append(button('Favorilere ekle',async()=>{
   if(busy||ticket!==selection||run!==queryEpoch)return;
   busy=true;message('Favori doğrulanıyor…','loading');
   try{
    const saved=read(),fresh=await verifyCandidate(candidate,signal);
    check(ticket===selection&&run===queryEpoch&&same(item,fresh),'favorite_stale');
    await mutate(saved.raw,items=>{check(ticket===selection&&run===queryEpoch&&!items.some(x=>x.id===fresh.id),'favorite_conflict');return [...items,fresh]});
    message('Doğrulanmış mekân favorilere eklendi.','saved');
   }catch(e){message('Favori eklenmedi; eski liste korunuyor.','error')}
   finally{busy=false;renderFavorites()}
  },'save-favorite'));
 }catch(e){if(ticket===selection&&run===queryEpoch){$('detail').dataset.status='error';$('detail').replaceChildren(el('p','Kayıt doğrulanamadı.'))}}
}
async function inspectFavorite(id){
 clearReview();const ticket=reviewEpoch,controller=new AbortController();reviewController=controller;
 try{
  const saved=read(),old=saved.items.find(x=>x.id===id);check(old,'favorite_missing');
  const hit=await life.resolve(id,controller.signal);
  if(ticket!==reviewEpoch)return;
  check(read().raw===saved.raw,'favorite_conflict');
  const review=$('review');review.hidden=false;review.replaceChildren(el('h2','Kaydedilen mekân'),el('p',describe(old)));
  review.dataset.status=hit.status;
  if(hit.status!=='active'&&hit.status!=='redirect_review'){
   review.append(el('p',hit.status==='unknown'?'Kimlik bilinmiyor; liste korunuyor.':'Kaldırılmış kayıt; liste korunuyor. Güncel konum sunulmuyor.'));
   return;
  }
  const proposed=snap(hit.record);
  if(hit.status==='active'&&same(old,proposed)){
   review.append(el('p','Kimlik ve kayıt bilgileri değişmedi. Favori aynen korunuyor.'));return;
  }
  review.dataset.status=hit.status==='active'?'metadata_review':'redirect_review';
  review.append(el('h2','Doğrulanmış yeni kayıt'),el('p',describe(proposed)),el('p','Onay olmadan kimlik veya koordinat değişmez.'));
  review.append(button('Vazgeç',()=>clearReview(),'cancel-review'),button('Değişikliği onayla',async()=>{
   if(busy||ticket!==reviewEpoch)return;busy=true;message('Değişiklik doğrulanıyor…','loading');
   try{
    const again=await life.resolve(id,controller.signal);
    check(ticket===reviewEpoch&&again.status===hit.status&&same(proposed,snap(again.record)),'proposal_changed');
    await mutate(saved.raw,items=>{
     check(ticket===reviewEpoch&&!items.some(x=>x.id!==id&&x.id===proposed.id),'favorite_conflict');
     return items.map(x=>x.id===id?proposed:x);
    });
    message('Onaylanan favori güncellendi.','saved');
   }catch(e){message('Favori güncellenmedi; eski liste korunuyor.','error')}
   finally{busy=false;renderFavorites()}
  },'confirm-review'));
 }catch(e){if(ticket===reviewEpoch){clearReview();message('Kimlik doğrulanamadı; favori korunuyor.','error')}}
}
async function advance(run){
 if(run!==queryEpoch||!cursor||done||queryBusy)return;
 queryBusy=true;controls();message('Adaylar yükleniyor…','loading');
 try{
  const batch=await cursor.next(ac.signal);if(run!==queryEpoch)return;
  done=batch.status==='complete';clearDetail();$('results').replaceChildren();
  for(const candidate of batch.results){
   const card=el('article');card.dataset.id=candidate.id;card.append(el('h2',candidate.key),el('small',candidate.id),el('div'),button('Kaydı doğrula',()=>inspectCandidate(candidate)));$('results').append(card);
  }
  message((done?'Arama tamamlandı.':'Arama henüz tamamlanmadı.')+' Bu grupta '+batch.results.length+' aday.',batch.status);
 }catch(e){if(run===queryEpoch)message('Arama doğrulanamadı; yeniden dene.','error')}
 finally{if(run===queryEpoch){queryBusy=false;controls()}}
}
$('search-form').addEventListener('submit',async e=>{
 e.preventDefault();if(!discovery||!life)return;
 queryEpoch++;const run=queryEpoch;ac?.abort();ac=new AbortController();cursor=null;done=false;queryBusy=false;clearDetail();$('results').replaceChildren();controls();
 try{const c=await discovery.search($('query').value);if(run!==queryEpoch)return;cursor=c;await advance(run)}
 catch(e){if(run===queryEpoch){done=true;controls();message('Arama geçersiz.','error')}}
});
$('next').addEventListener('click',()=>advance(queryEpoch));
window.addEventListener('storage',e=>{if(e.key===KEY||e.key===null){clearDetail();renderFavorites();message('Liste başka sekmede değişti.','conflict')}});
(async()=>{
 try{
  check(pins&&[pins.bundleRelease,pins.expectedDataRelease,pins.expectedDiscoveryRelease,pins.expectedLifecycleRelease].every(hex),'bundle_pins');
  const [d,l]=await Promise.all([AtlasDiscoveryReader.open(undefined,{expectedRelease:pins.expectedDiscoveryRelease,expectedDataRelease:pins.expectedDataRelease}),AtlasLifecycleReader.open(undefined,{expectedRelease:pins.expectedLifecycleRelease,expectedDataRelease:pins.expectedDataRelease})]);
  check(d.index.data_release===l.index.data_release,'bundle_pin_mismatch');
  discovery=d;life=l;$('release-label').textContent='Doğrulanmış örnek sürüm: '+pins.bundleRelease.slice(0,12);
  controls();message('Ortak sürüm hazır.','ready');renderFavorites();
 }catch(e){discovery=life=null;controls();message('Ortak sürüm doğrulanamadı; arama ve favori değişiklikleri kapalı.','error');renderFavorites()}
})();
})();
