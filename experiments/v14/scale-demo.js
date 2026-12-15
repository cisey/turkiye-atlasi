/* V14C isolated mobile list prototype. No map service, no real data. */
(() => {
'use strict';
const $=id=>document.getElementById(id),labels={gezi:'Gezi',lezzet:'Lezzet',akaryakit:'Akaryakıt',sarj:'Şarj'};
const province=$('province'),kind=$('kind'),district=$('district'),cards=$('cards'),state=$('state'),summary=$('summary'),prev=$('prev'),next=$('next');
let reader=null,directory=null,result=null,chunk=0,generation=0,controller=null,lookupController=null;
function option(value,label){const o=document.createElement('option');o.value=value;o.textContent=label;return o}
function begin(){
 controller?.abort();lookupController?.abort();lookupController=null;$('lookup-state').textContent='';$('resolve').disabled=true;
 controller=new AbortController();const ticket=++generation;
 cards.replaceChildren();result=null;summary.textContent='';state.textContent='Yükleniyor…';state.dataset.status='loading';prev.disabled=next.disabled=true;province.disabled=kind.disabled=district.disabled=true;return {ticket,signal:controller.signal};
}
function fail(e,ticket){if(ticket!==generation)return;cards.replaceChildren();result=null;summary.textContent='';state.textContent='Veri doğrulanamadı. Kayıt gösterilmiyor. ('+e.message+')';state.dataset.status='error';province.disabled=!reader;kind.disabled=!directory;district.disabled=!directory;prev.disabled=next.disabled=true;$('resolve').disabled=!reader}
function render(){
 const start=chunk*50,rows=result.records.slice(start,start+50);cards.replaceChildren();
 for(const row of rows){const a=document.createElement('article');a.dataset.id=row.id;const h=document.createElement('h2');h.textContent=row.name;const s=document.createElement('small');s.textContent=labels[row.type]+' · '+row.district_id;const b=document.createElement('button');b.type='button';b.textContent='Kimliği seç';b.addEventListener('click',()=>{$('lookup').value=row.id});a.append(h,s,document.createElement('br'),b);cards.append(a)}
 const offset=result.offset+start;
 summary.textContent=(offset+1)+'–'+(offset+rows.length)+' / '+result.count+' kayıt · '+(result.page+1)+'/'+result.pages+' veri sayfası';
 prev.disabled=result.page===0&&chunk===0;next.disabled=result.page===result.pages-1&&start+50>=result.records.length;
 state.textContent='Doğrulanan örnek kayıtlar';state.dataset.status='ready';province.disabled=kind.disabled=district.disabled=false;$('resolve').disabled=false;
}
async function loadPage(n=0,last=false){
 const {ticket,signal}=begin();
 try{const value=await reader.page(province.value,kind.value,district.value,n,signal);if(ticket!==generation)return;if(!value){state.textContent='Bu seçimde kayıt yok.';state.dataset.status='empty';province.disabled=kind.disabled=district.disabled=false;$('resolve').disabled=false;return}result=value;chunk=last?Math.floor((value.records.length-1)/50):0;render()}catch(e){fail(e,ticket)}
}
function districts(preferred=''){const values=directory.groups.filter(g=>g.kind===kind.value);district.replaceChildren(...values.map(g=>option(g.district,g.district+' · '+g.count)));if(values.some(g=>g.district===preferred))district.value=preferred}
async function chooseProvince(preferredKind='sarj',preferredDistrict=''){
 const {ticket,signal}=begin();directory=null;
 try{const x=await reader.province(province.value,signal);if(ticket!==generation)return;if(!x||!x.groups.length)throw Error('province_empty');directory=x;const kinds=[...new Set(x.groups.map(g=>g.kind))];kind.replaceChildren(...kinds.map(k=>option(k,labels[k])));if(kinds.includes(preferredKind))kind.value=preferredKind;districts(preferredDistrict);await loadPage()}catch(e){fail(e,ticket)}
}
async function boot(){
 const {ticket,signal}=begin();reader=null;directory=null;$('total').textContent='Veri dizini yükleniyor…';
 try{const x=await AtlasScaleReader.open(signal);if(ticket!==generation)return;reader=x;$('total').textContent=x.index.count+' sentetik kayıt · '+Object.keys(x.index.provinces).length+' il';const codes=Object.keys(x.index.provinces).sort();province.replaceChildren(...codes.map(c=>option(c,c)));if(!codes.length){kind.replaceChildren();district.replaceChildren();state.textContent='Bu sürümde örnek kayıt yok.';state.dataset.status='empty';return}if(codes.includes('41'))province.value='41';await chooseProvince('sarj','demo-41-1')}catch(e){fail(e,ticket)}
}
province.addEventListener('change',()=>chooseProvince());kind.addEventListener('change',()=>{districts();loadPage()});district.addEventListener('change',()=>loadPage());$('retry').addEventListener('click',boot);
prev.addEventListener('click',()=>{if(!result)return;if(chunk>0){chunk--;render()}else if(result.page>0)loadPage(result.page-1,true)});
next.addEventListener('click',()=>{if(!result)return;if((chunk+1)*50<result.records.length){chunk++;render()}else if(result.page+1<result.pages)loadPage(result.page+1)});
$('resolve').addEventListener('click',async()=>{
 if(!reader)return;lookupController?.abort();const c=new AbortController();lookupController=c;const ticket=generation;$('resolve').disabled=true;$('lookup-state').textContent='Kimlik doğrulanıyor…';
 try{const hit=await reader.resolve($('lookup').value.trim(),c.signal);if(ticket===generation&&lookupController===c)$('lookup-state').textContent=hit?'Doğrulandı: '+hit.record.name:'Bu sürümde kimlik bulunamadı.'}catch(e){if(ticket===generation&&lookupController===c)$('lookup-state').textContent='Kimlik doğrulanamadı. ('+e.message+')'}finally{if(ticket===generation&&lookupController===c)$('resolve').disabled=false}
});
boot();
})();
