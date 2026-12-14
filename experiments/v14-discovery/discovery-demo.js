/* Isolated synthetic discovery UI; no geolocation, external map or storage. */
(() => {
'use strict';
const $=id=>document.getElementById(id);
const status=$('status'),results=$('results'),detail=$('detail'),plot=$('plot'),map=$('map');
const fields=['south','west','north','east'];
const routes={diagonal:[{lat:35,lon:25},{lat:36,lon:26}],middle:[{lat:40.25,lon:30.1},{lat:40.25,lon:30.5}],dense:[{lat:40,lon:29.9},{lat:40,lon:30.1}],empty:[{lat:38,lon:27},{lat:38,lon:28}]};
const label={gezi:'Gezi',lezzet:'Lezzet',akaryakit:'Akaryakıt',sarj:'Şarj'};
let reader=null,cursor=null,controller=null,epoch=0,total=0,done=false,mode=null,detailController=null,selection=0,route=null;
const node=(tag,text)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;return e};
function message(text,state){status.textContent=text;status.dataset.status=state}
function controls(busy=false){
 $('search').disabled=!reader;$('bbox').disabled=!reader;$('corridor').disabled=!reader;
 $('next').disabled=!cursor||done||busy;$('cancel').disabled=!busy;
}
function clearDetail(){selection++;detailController?.abort();detailController=null;detail.hidden=true;detail.replaceChildren()}
function reset(){
 epoch++;controller?.abort();controller=null;cursor=null;total=0;done=false;route=null;
 clearDetail();results.replaceChildren();plot.hidden=true;map.replaceChildren();controls();
}
function draw(rows){
 map.replaceChildren();plot.hidden=mode==='names';if(plot.hidden)return;
 const groups=new Map();
 for(const r of rows){
  const x=Math.min(7,Math.floor((r.lon-25)/21*8)),y=Math.min(3,Math.floor((43-r.lat)/8*4));
  const key=x+','+y,g=groups.get(key)||{x,y,count:0};g.count++;groups.set(key,g);
 }
 const svg=(tag,attrs,text)=>{const e=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,String(v));if(text!==undefined)e.textContent=text;return e};
 for(let x=1;x<8;x++)map.append(svg('line',{x1:x*40,y1:0,x2:x*40,y2:180,stroke:'#364b60'}));
 for(let y=1;y<4;y++)map.append(svg('line',{x1:0,y1:y*45,x2:320,y2:y*45,stroke:'#364b60'}));
 if(mode==='corridor'&&route){
  const points=route.map(p=>((p.lon-25)/21*320)+','+((43-p.lat)/8*180)).join(' ');
  map.append(svg('polyline',{points,fill:'none',stroke:'#8dd5ff','stroke-width':2}));
 }
 for(const g of groups.values()){
  const x=g.x*40+20,y=g.y*45+22.5;
  map.append(svg('circle',{cx:x,cy:y,r:Math.min(18,9+Math.sqrt(g.count)),fill:'#275f85',stroke:'#b4d9f2','data-count':g.count}),
             svg('text',{x,y:y+4,'text-anchor':'middle','font-size':11,fill:'white'},g.count));
 }
}
async function inspect(candidate){
 clearDetail();const ticket=selection,run=epoch;const ac=new AbortController();detailController=ac;
 detail.hidden=false;detail.append(node('p','Asıl kayıt doğrulanıyor…'));detail.dataset.status='loading';
 try{
  const hit=await reader.resolve(candidate,ac.signal);
  if(run!==epoch||ticket!==selection)return;
  const row=hit.record;detail.replaceChildren(node('h2',row.name),node('p',label[row.type]+' · İl kodu '+row.province_code),
   node('p','Sentetik koordinat: '+row.lat+', '+row.lon),node('small','Kimlik: '+row.id));
  if(Object.hasOwn(candidate,'geometry_offset_m'))detail.append(node('p','Çizgiye yaklaşık uzaklık: '+Math.round(candidate.geometry_offset_m)+' m. Sürüş sapması ve erişim doğrulanmadı.'));
  detail.dataset.status='verified';
 }catch(e){if(run===epoch&&ticket===selection){detail.replaceChildren(node('p','Kayıt doğrulanamadı. Konum gösterilmiyor.'));detail.dataset.status='error'}}
 finally{if(detailController===ac)detailController=null}
}
function render(rows){
 clearDetail();results.replaceChildren();
 for(const row of rows){
  const card=node('article');card.dataset.id=row.id;
  const title=Object.hasOwn(row,'key')?'Arama adayı: '+row.key:'Konum adayı';
  card.append(node('h2',title),node('p',label[row.kind]+' · İl kodu '+row.province),
              node('small',row.id));
  if(Object.hasOwn(row,'geometry_offset_m')){
   card.append(node('p','Çizgiye yaklaşık uzaklık: '+Math.round(row.geometry_offset_m)+' m'),
    node('small','Sürüş sapması ve erişim doğrulanmadı.'));card.dataset.offset=String(row.geometry_offset_m);
  }
  const button=node('button','Kaydı doğrula');button.type='button';button.addEventListener('click',()=>inspect(row));card.append(node('div'),button);results.append(card);
 }
 draw(rows);
}
async function advance(run){
 if(run!==epoch||!cursor||done)return;
 controller?.abort();const ac=new AbortController();controller=ac;controls(true);
 message('Sonuçlar doğrulanıyor…','loading');
 try{
  const batch=await cursor.next(ac.signal);
  if(run!==epoch||ac.signal.aborted)return;
  total+=batch.results.length;done=batch.status==='complete';render(batch.results);
  message((done?'Arama tamamlandı.':'Arama henüz tamamlanmadı.')+' Şimdiye kadar '+total+' aday; bu grupta '+batch.results.length+'.',done?'complete':'partial');
 }catch(e){if(run===epoch&&!ac.signal.aborted)message('Veri doğrulanamadı. Aynı adımı yeniden deneyebilirsin.','error')}
 finally{if(run===epoch&&controller===ac){controller=null;controls()}}
}
async function start(kind){
 if(!reader)return;reset();mode=kind;const run=epoch;controls(true);message('Sorgu hazırlanıyor…','loading');
 try{
  let next;
  if(kind==='names')next=await reader.search($('query').value);
  else if(kind==='corridor'){route=routes[$('route-preset').value];next=reader.corridor(route,$('width').valueAsNumber)}
  else next=reader.bbox(...fields.map(id=>$(id).valueAsNumber));
  if(run!==epoch)return;cursor=next;await advance(run);
 }catch(e){if(run===epoch){message('Geçersiz arama, alan veya koridor. Girdi sınırlarını kontrol et.','error');controls()}}
}
$('search-form').addEventListener('submit',e=>{e.preventDefault();start('names')});
$('bbox-form').addEventListener('submit',e=>{e.preventDefault();start('cells')});
$('corridor-form').addEventListener('submit',e=>{e.preventDefault();start('corridor')});
$('preset').addEventListener('change',()=>{$('preset').value.split(',').forEach((v,i)=>{$(fields[i]).value=v})});
$('next').addEventListener('click',()=>advance(epoch));
$('cancel').addEventListener('click',()=>{reset();message('Sorgu iptal edildi.','cancelled')});
(async()=>{
 try{reader=await AtlasDiscoveryReader.open(undefined,globalThis.ATLAS_DISCOVERY_FIXTURE);controls();message('Doğrulanmış örnek veri hazır.','ready')}
 catch(e){message('Örnek veri doğrulanamadı. Sorgular kapalı.','error')}
})();
})();
