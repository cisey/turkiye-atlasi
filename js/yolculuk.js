/* Synthetic journey: no routing service, no real road claims. */
(() => {
'use strict';
const $=id=>document.getElementById(id);
if(!$('journey-panel'))return;
const names={gezi:'Gezi',lezzet:'Lezzet',akaryakit:'Akaryakıt',sarj:'Şarj'};
const provinces={'41':'Kocaeli','54':'Sakarya'};
let rows=[],byId=new Map(),stops=[],loading=false,release=null,stale=false,attempted=false;
const MAX_STOPS=10;
const scaleMode=new URLSearchParams(location.search).get('veri')==='v3'&&!globalThis.ATLAS_PREVIEW_BYTES;
let scaleReader=null,scaleDirectory=null;
const MAX_SCALE_PAGES=4,MAX_SCALE_ROWS=1000;
let loadedPages=new Map(),appendPageButton=null,scanButton=null,scanStatus=null,scanSignature=null,scanState=null,scanController=null;
const extraStops=new Map(),lookup=id=>byId.get(id)||extraStops.get(id);
function planSignature(){return JSON.stringify([release,start.value,...stops,end.value,$('trip-radius').value,$('trip-type').value])}
function resetScan(message){
 scanController?.abort(Error('plan_changed'));scanState=null;scanSignature=null;
 if(scanStatus)scanStatus.textContent=message;
}
function updateScan(){
 if(!scanButton)return;
 if(scanSignature&&(stale||scanSignature!==planSignature()))resetScan('Plan veya filtre değişti; çevre aramasını yeniden yapabilirsin.');
 scanButton.disabled=loading||stale||!release||!start.value||!end.value||start.value===end.value;
 scanButton.textContent=scanState&&scanState.next<scanState.ordered.length?'Sonraki veri sayfalarını tara':scanState?'Çevre aramasını yeniden başlat':'Güzergâh çevresindeki örnekleri ara';
}
const start=$('trip-start'),end=$('trip-end'),stop=$('trip-stop'),status=$('trip-status');
const rad=v=>v*Math.PI/180,R=6371.0088;
function distance(a,b){
 const dlat=rad(b.lat-a.lat),dlon=rad(b.lon-a.lon);
 const h=Math.sin(dlat/2)**2+Math.cos(rad(a.lat))*Math.cos(rad(b.lat))*Math.sin(dlon/2)**2;
 return 2*R*Math.asin(Math.sqrt(Math.min(1,Math.max(0,h))));
}
function projection(points){
 const lat=points.reduce((s,p)=>s+p.lat,0)/points.length,lon=points.reduce((s,p)=>s+p.lon,0)/points.length;
 return p=>[(p.lon-lon)*Math.PI/180*R*Math.cos(rad(lat)),(p.lat-lat)*Math.PI/180*R];
}
function near(p,a,b){
 const dx=b[0]-a[0],dy=b[1]-a[1],den=dx*dx+dy*dy;
 const t=den?Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/den)):0;
 return {t,d:Math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)};
}
function element(tag,text){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;return e}
function opt(value,text){const e=element('option',text);e.value=value;return e}
function button(text,action,label){const e=element('button',text);e.type='button';if(label)e.setAttribute('aria-label',label);e.addEventListener('click',action);return e}
function fill(select,list,placeholder){
 const previous=select.value;select.replaceChildren(opt('',placeholder));
 for(const r of list)select.append(opt(r.id,r.name+' · '+(provinces[r.province_code]||'İl '+r.province_code)));
 if(list.some(r=>r.id===previous))select.value=previous;
}
function stopChoices(){
 const saved=AtlasFavorites.read(),ids=new Set(saved.items.filter(x=>AtlasFavorites.matches(x,byId.get(x.id),release)).map(x=>x.id));
 const only=$('trip-only-favorites').checked;
 fill(stop,rows.filter(r=>r.id!==start.value&&r.id!==end.value&&!stops.includes(r.id)&&(!only||ids.has(r.id))),'Durak seç');
 if(only&&saved.status!=='ok')status.textContent=AtlasFavorites.message(saved.status);
 else if(only&&saved.items.length!==ids.size)status.textContent='Bazı favorilerin sürümü veya kimliği uyuşmuyor; otomatik durak eklenmedi.';
 else if(release&&!stale)status.textContent=rows.length+' sentetik kayıt · sürüm '+release.slice(0,12)+(scaleMode?'. '+loadedPages.size+' seçili veri sayfası · '+new Set(rows.map(r=>r.province_code)).size+' il; tüm güzergâh değildir.':'. Gerçek yolculuk için kullanma.');
 $('trip-add').disabled=stops.length>=MAX_STOPS||stale;
}
function svg(tag,attrs,text){const e=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);if(text!==undefined)e.textContent=text;return e}
function draw(points,candidates){
 const plot=$('trip-plot');plot.replaceChildren();if(!points.length)return;
 const project=projection(points),all=[...points,...candidates.map(c=>c.row)],xy=all.map(project);
 const xs=xy.map(p=>p[0]),ys=xy.map(p=>p[1]),minx=Math.min(...xs),maxx=Math.max(...xs),miny=Math.min(...ys),maxy=Math.max(...ys);
 const scale=Math.min(264/Math.max(maxx-minx,1),146/Math.max(maxy-miny,1));
 const pos=p=>{const [x,y]=project(p);return [160+(x-(minx+maxx)/2)*scale,100-(y-(miny+maxy)/2)*scale]};
 plot.append(svg('polyline',{points:points.map(p=>pos(p).join(',')).join(' '),fill:'none',stroke:'#17664e','stroke-width':3,'stroke-dasharray':'6 4'}));
 for(const c of candidates){const [x,y]=pos(c.row);plot.append(svg('circle',{cx:x,cy:y,r:4,fill:'#c47b28'}))}
 // Multiple stops at identical coordinates stay separate in the list; group their map labels.
 const groups=new Map();points.forEach((p,i)=>{const key=p.lat+','+p.lon;if(!groups.has(key))groups.set(key,{p,labels:[]});groups.get(key).labels.push(i+1)});
 for(const g of groups.values()){const [x,y]=pos(g.p);plot.append(svg('circle',{cx:x,cy:y,r:9,fill:'#17664e',stroke:'#fff','stroke-width':2}),svg('text',{x,y:y+3,'text-anchor':'middle',fill:'#fff','font-size':8},g.labels.length===1?String(g.labels[0]):String(g.labels.length)+'×'))}
 plot.append(svg('text',{x:10,y:192,fill:'#314b3e','font-size':10},'↑ Kuzey · yaklaşık şema'));
}
function nearbyMatches(list,points,radius,kind,ids){
 const project=projection(points),xy=points.map(project),matches=[];
 for(const row of list){
  if(ids.includes(row.id)||(kind&&row.type!==kind))continue;
  const p=project(row);let best=null,along=0;
  for(let i=1;i<xy.length;i++){
   const result=near(p,xy[i-1],xy[i]);const len=Math.hypot(xy[i][0]-xy[i-1][0],xy[i][1]-xy[i-1][1]);
   if(!best||result.d<best.d)best={d:result.d,along:along+result.t*len};
   along+=len;
  }
  if(best&&best.d<=radius)matches.push({row,...best});
 }
 return matches.sort((a,b)=>a.along-b.along||a.d-b.d||a.row.id.localeCompare(b.row.id));
}
function render(){
 for(const id of extraStops.keys())if(!stops.includes(id))extraStops.delete(id);
 const list=$('trip-stops'),nearby=$('trip-nearby');list.replaceChildren();nearby.replaceChildren();
 stopChoices();updateScan();
 if(!start.value||!end.value||start.value===end.value){$('trip-distance').textContent='Farklı başlangıç ve varış kayıtları seç.';draw([],[]);return}
 const ids=[start.value,...stops,end.value],points=ids.map(lookup);
 if(points.some(p=>!p)){ $('trip-distance').textContent='Durak bulunamadı.';draw([],[]);return}
 let total=0;
 for(let i=0;i<points.length;i++){
  const p=points[i],li=element('li'),text=element('span',(i===0?'Başlangıç':i===points.length-1?'Varış':'Ara durak')+' · '+p.name);
  li.append(text);
  if(i>0){const km=distance(points[i-1],p);total+=km;li.append(element('small',km.toFixed(1)+' km kuş uçuşu'))}
  if(i>0&&i<points.length-1){
   const actions=element('div');actions.className='trip-actions';const j=i-1;
   const up=button('↑',()=>{[stops[j-1],stops[j]]=[stops[j],stops[j-1]];render()},'Durağı yukarı taşı');up.disabled=j===0;
   const down=button('↓',()=>{[stops[j],stops[j+1]]=[stops[j+1],stops[j]];render()},'Durağı aşağı taşı');down.disabled=j===stops.length-1;
   actions.append(up,down,button('Çıkar',()=>{stops.splice(j,1);render()},'Durağı çıkar'));li.append(actions)
  }
  list.append(li);
 }
 $('trip-distance').textContent=total.toLocaleString('tr-TR',{minimumFractionDigits:1,maximumFractionDigits:1})+' km · kuş uçuşu bağlantı toplamı';
 const radius=Number($('trip-radius').value),kind=$('trip-type').value;
 const active=scaleMode&&scanState&&scanSignature===planSignature();
 const candidates=active?scanState.matches:nearbyMatches(rows,points,radius,kind,ids);
 const offset=active?scanState.cardPage*50:0;
 const shown=scaleMode?candidates.slice(offset,offset+50):candidates;
 if(active){
  nearby.append(element('p','Bu grup: '+candidates.length+' eşleşme · '+(shown.length?offset+1:0)+'–'+(offset+shown.length)+' gösteriliyor. Önceki grupların sonuçları bellekte biriktirilmez; eklenen duraklar korunur.'));
  const nav=element('div');nav.className='trip-actions';
  const prev=button('Önceki 50',()=>{scanState.cardPage--;render()}),next=button('Sonraki 50',()=>{scanState.cardPage++;render()});
  prev.id='trip-corridor-prev';next.id='trip-corridor-next';prev.disabled=loading||offset===0;next.disabled=loading||offset+50>=candidates.length;nav.append(prev,next);nearby.append(nav);
 }else if(scaleMode&&candidates.length>shown.length)nearby.append(element('p','İlk '+shown.length+' / '+candidates.length+' yüklenen sayfalardaki örnek sonuç.'));
 for(const c of shown){
  const card=element('article');card.className='favorite-card';card.dataset.recordId=c.row.id;
  const add=button('Ara durağa ekle',()=>{if(!loading&&!stale&&stops.length<MAX_STOPS&&!stops.includes(c.row.id)&&c.row.id!==start.value&&c.row.id!==end.value){if(!byId.has(c.row.id))extraStops.set(c.row.id,c.row);stops.push(c.row.id);render()}});
  add.disabled=loading||stale||stops.length>=MAX_STOPS;
  card.append(element('h3',c.row.name),element('p',names[c.row.type]+' · '+c.d.toFixed(1)+' km çizgiye uzaklık'),add);nearby.append(card)
 }
 if(!candidates.length)nearby.append(element('p',active?(scanState.next<scanState.ordered.length?'Bu grupta yakın örnek kayıt yok. Kalan grupları tarayabilirsin.':'Son tarama grubunda yakın örnek kayıt yok; aday taraması tamamlandı.'):'Yüklenen sayfalarda seçilen yakınlıkta örnek kayıt yok.'));
 draw(points,shown);
}
let scaleProvince,scaleKind,scaleDistrict,scalePage;
if(!globalThis.ATLAS_PREVIEW_BYTES&&['http:','https:'].includes(location.protocol)){
 const link=element('a',scaleMode?'Küçük örnek yolculuğa dön':'Parçalı yolculuk önizlemesini aç');
 link.className='favorite-open';link.href=scaleMode?'./yolculuk.html':'./yolculuk.html?veri=v3';status.before(link);
}
if(scaleMode){
 const panel=element('div');panel.className='trip-fields';
 const notice=element('p','V3 sentetik önizleme: en fazla dört seçili veri sayfasını birleştirip farklı illerden durak seçebilirsin. Otomatik çevre araması dört sayfalık gruplarla ilerler; grup sonuçları ayrı, seçilen ara duraklar korunur. Gerçek yol taraması değildir.');notice.className='notice';status.before(notice,panel);
 function field(id,label){const wrap=element('label',label),select=element('select');select.id=id;wrap.append(select);panel.append(wrap);return select}
 scaleProvince=field('trip-v3-province','İl');scaleKind=field('trip-v3-kind','Kategori');scaleDistrict=field('trip-v3-district','Örnek ilçe');scalePage=field('trip-v3-page','Veri sayfası');
 $('trip-only-favorites').checked=false;
 $('trip-load').textContent='Veri dizinini aç';
 appendPageButton=button('Seçili sayfayı plana ekle',appendPage);appendPageButton.id='trip-v3-append';appendPageButton.disabled=true;panel.append(appendPageButton);
 scanButton=button('Güzergâh çevresindeki örnekleri ara',scanCorridor);scanButton.id='trip-v3-corridor';scanButton.disabled=true;
 scanStatus=element('p','Önce başlangıç ve varış seç. Arama düz çizgi çevresinde ve veri bütçesiyle sınırlıdır.');scanStatus.id='trip-corridor-status';scanStatus.className='notice';scanStatus.setAttribute('role','status');$('trip-nearby').before(scanButton,scanStatus);
 for(const s of [scaleProvince,scaleKind,scaleDistrict,scalePage])s.disabled=true;
 function pages(){
  const group=scaleDirectory?.groups.find(g=>g.kind===scaleKind.value&&g.district===scaleDistrict.value);
  scalePage.replaceChildren(...(group?.pages||[]).map((p,i)=>opt(String(i),'Sayfa '+(i+1)+' · '+p.count+' kayıt')));
 }
 function districts(){const groups=scaleDirectory?.groups.filter(g=>g.kind===scaleKind.value)||[];scaleDistrict.replaceChildren(...groups.map(g=>opt(g.district,g.district+' · '+g.count)));pages()}
 async function directory(){
  scaleDirectory=await scaleReader.province(scaleProvince.value);
  const kinds=[...new Set((scaleDirectory?.groups||[]).map(g=>g.kind))];
  scaleKind.replaceChildren(...kinds.map(k=>opt(k,names[k])));districts();
 }
 function lockControls(value){for(const s of [scaleProvince,scaleKind,scaleDistrict,scalePage])s.disabled=value}
 async function changeProvince(){if(loading)return;loading=true;lockControls(true);$('trip-load').disabled=true;
  try{await directory();status.textContent='Yeni veri sayfası seçildi. Durakları yükleyerek uygula.'}
  catch(e){scaleDirectory=null;scaleKind.replaceChildren();scaleDistrict.replaceChildren();scalePage.replaceChildren();status.textContent='İl dizini doğrulanamadı. ('+e.message+')'}
  finally{loading=false;lockControls(false);$('trip-load').disabled=false;updateAppend()}
 }
 scaleProvince.addEventListener('change',changeProvince);scaleKind.addEventListener('change',()=>{districts();updateAppend()});scaleDistrict.addEventListener('change',()=>{pages();updateAppend()});
 async function openScale(){
  scaleReader=await AtlasScaleReader.open();
  const codes=Object.keys(scaleReader.index.provinces).sort();
  scaleProvince.replaceChildren(...codes.map(code=>opt(code,provinces[code]||'İl '+code)));
  if(codes.includes('41'))scaleProvince.value='41';
  await directory();lockControls(false);
  return {release:scaleReader.index.release,rows:[]};
 }
 async function scanCorridor(){
  if(loading||stale||!release||!start.value||!end.value||start.value===end.value)return;
  const signature=planSignature(),currentReader=scaleReader,pin=document.querySelector('meta[name="atlas-corridor-pin"]')?.content;
  const ids=[start.value,...stops,end.value],points=ids.map(lookup);
  const radius=Number($('trip-radius').value),kind=$('trip-type').value;
  if(scanState&&(scanState.next===scanState.ordered.length||scanState.pin!==pin))resetScan('Yeni arama başlatılıyor.');
  scanSignature=signature;const controller=new AbortController();scanController=controller;
  loading=true;lockControls(true);$('trip-load').disabled=true;updateAppend();updateScan();
  scanStatus.textContent='Güzergâh adayları doğrulanıyor…';render();
  try{
   const previous=scanState;
   const ordered=previous?.ordered||AtlasCorridor.candidates(await AtlasCorridor.load(currentReader.index,pin,controller.signal),points,radius,kind);
   const offset=previous?.next||0,choice=AtlasCorridor.batch(ordered,offset);
   const matches=[],seen=new Set();
   for(const p of choice.selected){
    const [code,type,district,n,count,s,w,north,east]=p;
    const result=await currentReader.page(code,type,district,n,controller.signal);
    if(!result||result.release!==release||result.records.length!==count)throw Error('corridor_page_mismatch');
    for(const row of result.records){
     if(seen.has(row.id)||row.lat<s/100000||row.lat>north/100000||row.lon<w/100000||row.lon>east/100000)throw Error('corridor_record_mismatch');
     seen.add(row.id);
    }
    matches.push(...nearbyMatches(result.records,points,radius,kind,ids));
   }
   if(controller.signal.aborted||stale||currentReader!==scaleReader||signature!==planSignature()||pin!==document.querySelector('meta[name="atlas-corridor-pin"]')?.content)throw Error('plan_changed');
   if(seen.size>MAX_SCALE_ROWS)throw Error('corridor_budget');
   matches.sort((a,b)=>a.along-b.along||a.d-b.d||a.row.id.localeCompare(b.row.id));
   // One group at a time; no downloaded page is appended to endpoint choices.
   scanState={ordered,next:choice.next,pin,matches,cardPage:0,totalMatches:(previous?.totalMatches||0)+matches.length};
   scanStatus.textContent=choice.next+'/'+ordered.length+' aday sayfa tarandı · toplam '+scanState.totalMatches+' geometrik eşleşme · '+choice.remaining+' aday sayfa kaldı. '+(choice.done?'Aday taraması tamamlandı.':'Sonraki gruba geçebilirsin.')+' Sentetik düz çizgi; gerçek sürüş değil.';
  }catch(e){if(!controller.signal.aborted)scanStatus.textContent='Çevre araması tamamlanamadı; mevcut plan ve önceki grup korunuyor. ('+e.message+')'}
  finally{if(scanController===controller)scanController=null;loading=false;lockControls(false);$('trip-load').disabled=false;updateAppend();render()}
 }
 function pageKey(){return [scaleProvince.value,scaleKind.value,scaleDistrict.value,scalePage.value].join(':')}
 function updateAppend(){appendPageButton.disabled=loading||stale||!release||!rows.length||loadedPages.size>=MAX_SCALE_PAGES||!scalePage.value;updateScan()}
 async function appendPage(){
  if(loading||stale||!release||!rows.length||loadedPages.size>=MAX_SCALE_PAGES)return;
  const key=pageKey();
  if(loadedPages.has(key)){status.textContent='Bu veri sayfası zaten planda; kayıtlar tekrar eklenmedi.';return}
  loading=true;lockControls(true);$('trip-load').disabled=true;updateAppend();
  try{
   const data=await loadScale();
   if(data.release!==release||data.key!==key)throw Error('release_or_selection_changed');
   if(rows.length+data.rows.length>MAX_SCALE_ROWS)throw Error('row_limit');
   if(data.rows.some(r=>byId.has(r.id))||new Set(data.rows.map(r=>r.id)).size!==data.rows.length)throw Error('duplicate_page_identity');
   // Commit only after every row passes. Keep existing endpoint and stop selections.
   rows=[...rows,...data.rows];byId=new Map(rows.map(r=>[r.id,r]));loadedPages.set(key,data.rows.length);
   fill(start,rows,'Başlangıç seç');fill(end,rows,'Varış seç');render();
  }catch(e){status.textContent='Sayfa eklenemedi; mevcut plan değişmedi. ('+e.message+')'}
  finally{const last=status.textContent;loading=false;lockControls(false);$('trip-load').disabled=false;updateAppend();render();if(last.startsWith('Sayfa eklenemedi'))status.textContent=last}
 }
 scalePage.addEventListener('change',updateAppend);
 async function loadScale(){
  if(!scaleReader){try{return await openScale()}catch(e){scaleReader=null;scaleDirectory=null;lockControls(true);throw e}}
  if(!scalePage.value&&scalePage.value!=='0')throw Error('empty_page');
  const key=pageKey();
  const value=await scaleReader.page(scaleProvince.value,scaleKind.value,scaleDistrict.value,Number(scalePage.value));
  if(!value)throw Error('empty_page');
  return {release:value.release,rows:value.records,key};
 }
 // The first click opens only the directory. The next loads the selected page.
 globalThis.AtlasJourneyScale=Object.freeze({load:loadScale});
}
async function load(){
 if(loading)return;
 if((start.value||end.value||stops.length)&&!confirm('Mevcut örnek plan yenilemede sıfırlanacak. Devam edilsin mi?'))return;
 loading=true;$('trip-load').disabled=true;$('trip-controls').hidden=true;status.textContent='Örnek paketler doğrulanıyor…';
 try{
  const refresh=attempted;attempted=true;
  const data=scaleMode?await AtlasJourneyScale.load():await AtlasPreviewData.all(refresh);
  if(scaleMode&&!data.rows.length){status.textContent='İl, kategori, ilçe ve veri sayfası seçip durakları yükle.';$('trip-load').textContent='Seçili sayfayı yükle';return}
  rows=data.rows;release=data.release;stale=false;byId=new Map(rows.map(r=>[r.id,r]));stops=[];extraStops.clear();if(scaleMode)resetScan('Önce başlangıç ve varış seç.');
  if(scaleMode)loadedPages=new Map([[data.key,rows.length]]);
  fill(start,rows,'Başlangıç seç');fill(end,rows,'Varış seç');start.value='';end.value='';
  $('trip-controls').hidden=false;status.textContent=rows.length+' doğrulanmış sentetik kayıt. Gerçek yolculuk için kullanma.';$('trip-load').textContent=scaleMode?'Seçili sayfayı yükle':'Örnek veriyi yenile';render();
 }catch(e){stale=true;status.textContent='Veri doğrulanamadı; önceki plan varsa bellekte korunuyor. ('+e.message+')'}
 finally{loading=false;$('trip-load').disabled=false;updateScan();if(appendPageButton)appendPageButton.disabled=stale||!rows.length||!release||loadedPages.size>=MAX_SCALE_PAGES||!scalePage.value}
}
for(const s of [start,end])s.addEventListener('change',()=>{stops=stops.filter(id=>id!==start.value&&id!==end.value);render()});
$('trip-add').addEventListener('click',()=>{const id=stop.value;if(!stale&&stops.length<MAX_STOPS&&byId.has(id)&&id!==start.value&&id!==end.value&&!stops.includes(id)){stops.push(id);render()}});
for(const id of ['trip-radius','trip-type','trip-only-favorites'])$(id).addEventListener('change',render);
window.addEventListener('atlas-favorites-change',()=>{if(rows.length&&!stale)stopChoices()});
window.addEventListener('atlas-release-change',e=>{if(release&&e.detail!==release){stale=true;resetScan('Veri sürümü değişti; arama durduruldu.');$('trip-controls').hidden=true;status.textContent='Veri sürümü değişti. Önceki plan bellekte korunuyor; yeni veriyi yüklemeden kullanılmaz.'}});
$('trip-load').addEventListener('click',load);
$('road-demo').addEventListener('click',()=>{
 const result=AtlasDemoRoad.scenario(AtlasRouteContract),out=$('road-result');
 out.replaceChildren();
 const fmt=v=>(v/1000).toLocaleString('tr-TR',{maximumFractionDigits:1,minimumFractionDigits:1})+' km';
 for(const [label,value] of [['Çizgiye uzaklık',Math.round(result.geometry_offset_m)+' m'],['Doğrudan örnek yol',fmt(result.base_m)],['İstasyondan geçen örnek yol',fmt(result.via_m)],['Ek ağ mesafesi',fmt(result.extra_m)]]){
  const p=element('p');p.append(element('span',label),element('strong',value));out.append(p);
 }
 out.append(element('small','Kurgusal yol ağı: yakın pin, aynı yönden giriş veya kısa sürüş sapması garantisi vermez.'));
});
})();
