/* Isolated demo only. Never accesses the existing v1/v2 favorite keys. */
(() => {
'use strict';
const KEY='turkiye-atlasi:synthetic-lifecycle-review:v1';
const $=id=>document.getElementById(id),status=$('status'),list=$('favorites'),review=$('review'),seed=$('seed');
const idOK=id=>typeof id==='string'&&/^synthetic:place:[a-f0-9]{32}$/.test(id);
const textOK=x=>typeof x==='string'&&x.startsWith('Sentetik ')&&[...x].length<=512&&!/\p{C}/u.test(x);
const exact=(x,keys)=>x&&typeof x==='object'&&!Array.isArray(x)&&Object.keys(x).length===keys.length&&keys.every(k=>Object.hasOwn(x,k));
const check=(x,code)=>{if(!x)throw Error(code)};
const el=(tag,text)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n};
let reader=null,generation=0,busy=false;
function read(){
 const raw=localStorage.getItem(KEY);
 if(raw===null)return {raw,items:[]};
 check(raw.length<=1024*1024,'favorite_size');
 const doc=JSON.parse(raw);
 check(exact(doc,['format','items'])&&doc.format==='atlas-synthetic-lifecycle-favorites-v1'&&Array.isArray(doc.items)&&doc.items.length<=500,'favorite_schema');
 const seen=new Set();
 for(const item of doc.items){
  check(exact(item,['id','name'])&&idOK(item.id)&&textOK(item.name)&&!seen.has(item.id),'favorite_schema');seen.add(item.id);
 }
 return {raw,items:doc.items};
}
function write(items){localStorage.setItem(KEY,JSON.stringify({format:'atlas-synthetic-lifecycle-favorites-v1',items}))}
async function lock(fn){
 check(navigator.locks?.request,'lock_unavailable');
 return navigator.locks.request(KEY,{mode:'exclusive'},fn);
}
function clearReview(){generation++;review.hidden=true;review.replaceChildren()}
function message(s){status.textContent=s}
function render(){
 clearReview();list.replaceChildren();
 try{
  const current=read();seed.disabled=busy||!reader||current.raw!==null;
  for(const item of current.items){
   const card=el('article');card.dataset.id=item.id;
   card.append(el('h2',item.name),el('small',item.id));
   const b=el('button','Kimliği incele');b.type='button';b.disabled=busy||!reader;b.addEventListener('click',()=>inspect(item.id));card.append(el('div'),b);list.append(card);
  }
 }catch{seed.disabled=true;message('Favori listesi okunamadı. Ham kayıt korunuyor.')}
}
async function inspect(id){
 clearReview();const ticket=generation;
 try{
  const saved=read(),item=saved.items.find(x=>x.id===id);check(item,'favorite_missing');
  message('Kimlik doğrulanıyor…');
  const result=await reader.resolve(id);
  if(ticket!==generation)return;
  check(read().raw===saved.raw,'favorite_conflict');
  review.hidden=false;review.dataset.status=result.status;
  review.append(el('h2',item.name));
  if(result.status==='active'){review.append(el('p','Aktif kayıt: '+result.record.name));message('Güncel kimlik doğrulandı. Eski favori değiştirilmedi.');return}
  if(result.status==='tombstone'||result.status==='redirect_retired'){review.append(el('p','Kalıcı olarak kaldırılmış. Eski favori korunuyor.'));message('Geçerli konum gösterilmiyor.');return}
  if(result.status==='unknown'){review.append(el('p','Kimlik bilinmiyor. Eski favori korunuyor.'));message('Otomatik eşleştirme yapılmadı.');return}
  check(result.status==='redirect_review','review_status');
  review.append(el('p','Birleştirme önerisi: '+result.record.name),el('small','Yeni kimlik: '+result.target_id));
  const cancel=el('button','Vazgeç'),accept=el('button','Favoriyi güncellemeyi onayla');
  cancel.id='cancel-review';accept.id='confirm-review';accept.type=cancel.type='button';
  cancel.addEventListener('click',()=>{clearReview();message('Değişiklik yapılmadı.')});
  accept.addEventListener('click',async()=>{
   if(busy||ticket!==generation)return;
   busy=true;accept.disabled=cancel.disabled=true;
   try{
    // Revalidate the same pinned proposal before taking the write lock.
    const fresh=await reader.resolve(id);
    check(fresh.status==='redirect_review'&&fresh.target_id===result.target_id&&fresh.record.name===result.record.name,'proposal_changed');
    await lock(()=>{
     check(ticket===generation,'favorite_conflict');
     const current=read();check(current.raw===saved.raw,'favorite_conflict');
     check(!current.items.some(x=>x.id===fresh.target_id),'favorite_duplicate');
     const next=current.items.map(x=>x.id===id?{id:fresh.target_id,name:fresh.record.name}:x);
     write(next);
    });
    message('Onaylanan favori güncellendi.');
   }catch(e){message(e.message==='favorite_duplicate'?'Yeni kimlik zaten favorilerde. Liste korunuyor.':'Güncelleme yapılmadı. Eski liste korunuyor. ('+e.message+')')}
   finally{busy=false;render()}
  });
  review.append(el('div'),cancel,accept);message('Öneriyi incele. Onay vermeden liste değişmez.');
 }catch(e){if(ticket===generation){clearReview();message('Kimlik doğrulanamadı. Favori korunuyor. ('+e.message+')')}}
}
seed.addEventListener('click',async()=>{
 try{
  await lock(()=>{check(read().raw===null,'favorite_conflict');const ids=globalThis.ATLAS_LIFECYCLE_FIXTURE.ids;write([0,1,3,5,6].map(i=>({id:ids[i],name:'Sentetik Ölçek '+(i+1)})).concat([{id:'synthetic:place:'+'f'.repeat(32),name:'Sentetik Bilinmeyen'}]))});
  render();message('Örnek favoriler hazır.');
 }catch(e){message('Örnek liste oluşturulmadı. ('+e.message+')')}
});
window.addEventListener('storage',e=>{if(e.key===KEY||e.key===null){render();message('Liste başka sekmede değişti. Yeniden incele.')}});
(async()=>{
 try{
  const {expectedRelease,expectedDataRelease}=globalThis.ATLAS_LIFECYCLE_FIXTURE;
  reader=await AtlasLifecycleReader.open(undefined,{expectedRelease,expectedDataRelease});render();message('Doğrulanmış örnek sürümler hazır.');
 }catch(e){message('Veri doğrulanamadı. Favoriler değiştirilmedi. ('+e.message+')');render()}
})();
})();
