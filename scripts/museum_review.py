"""Private mobile review preview. No production packages or published data."""
import argparse
import json
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from pyproj import Geod
from scripts.wikidata_pilot import read_entity, EXPECTED, profile
from scripts.topografya_review import TopografyaReview, bounded
from scripts.publication_policy import unique
from scripts.source_ingestion import revision, coordinates
from scripts.geo_validation import validate_location

GEOD=Geod(ellps="WGS84")
HOSTS={"dosim.ktb.gov.tr","muze.gov.tr","okuldisiogrenme.eba.gov.tr"}
def compare(row,pin):
    if pin is None:
        return None,"reference_pin_missing"
    if not isinstance(pin,list) or len(pin)!=2:
        raise ValueError("reference_pin")
    lat,lon=coordinates(*pin)
    metres=GEOD.inv(row["lon"],row["lat"],lon,lat)[2]
    # Diagnostic threshold, not a guarantee of building or entrance identity.
    return round(metres,1),"within_50m" if metres<=50 else "manual_review"

def evidence_rows(doc, evidence, spatial):
    if evidence.get("purpose")!="private_review_only" or evidence.get("reviewed_on")!="2026-12-13":
        raise ValueError("review_scope")
    seen=set()
    rows=[]
    for item in evidence["records"]:
        qid=item["qid"]
        if qid in seen or EXPECTED.get(qid)!=item["province"]:
            raise ValueError("review_identity")
        seen.add(qid)
        url=urlsplit(item["source"])
        if url.scheme!="https" or url.hostname not in HOSTS or url.username or url.password:
            raise ValueError("review_source")
        row=read_entity(qid,doc["entities"].get(qid))
        if row["revision"]!=item["revision"]:
            raise ValueError("entity_revision_changed")
        loc=spatial.reference.resolve({"41":"Kocaeli","54":"Sakarya"}[item["province"]],item["district"])
        if loc["status"]!="exact":
            raise ValueError("reference_district")
        result=validate_location(spatial.provinces,spatial.districts,row["lat"],row["lon"],item["province"],loc["district_id"])
        metres,comparison=compare(row,item["pin"])
        rows.append(dict(row,province=item["province"],district=item["district"],evidence_url=item["source"],
                         distance_m=metres,pin_comparison=comparison,spatial_status=result["status"],reference_pin=item["pin"],
                         publication_approved=False,entrance_verified=False))
    return rows

def render(rows):
    cards=[]
    labels={"41":"Kocaeli","54":"Sakarya"}
    for row in rows:
        safe=lambda value:escape(str(value),quote=True)
        province=labels[row["province"]]
        distance="Referans pin bulunamadı" if row["distance_m"] is None else str(row["distance_m"])+" m fark"
        status="Yakın pin eşleşmesi" if row["pin_comparison"]=="within_50m" else "Elle inceleme"
        lat,lon=coordinates(row["lat"],row["lon"])
        pin=row.get("reference_pin")
        if pin is not None:
            coordinates(*pin)
        mapdata=safe(json.dumps({"id":row["id"],"name":row["name"],"wiki":[lat,lon],"reference":pin},ensure_ascii=False,allow_nan=False))
        extra=row.get("location_review",{})
        review_html=""
        if "outline" in extra:
            o=extra["outline"]
            def outline_text(result):
                if result is None:
                    return "referans yok"
                return "çizili alan içinde/sınırında" if result["inside_or_boundary"] else f"çizili alana {result['distance_m']} m"
            review_html=f'<p class="sub">OSM yapı incelemesi: Wikidata {safe(outline_text(o["wiki"]))}; kurum {safe(outline_text(o["reference"]))}. Ortak QID, bağımsızlık kanıtı değildir. <a href="https://www.openstreetmap.org/way/{safe(o["way"])}" target="_blank" rel="noopener noreferrer">OSM kaydı</a></p>'
        if "second_pin" in extra:
            review_html+=f'<p class="sub">İkinci kurum pini: Wikidata ile {safe(extra["second_pin"]["wiki_m"])} m, ilk kurum piniyle {safe(extra["second_pin"]["reference_m"])} m fark. <a href="https://okuldisiogrenme.eba.gov.tr/mekan-detay/sakarya-muzesi-46" target="_blank" rel="noopener noreferrer">MEB kaydı</a></p>'
        if extra.get("landmark"):
            review_html+='<p class="sub">İl Kültür ve Turizm Müdürlüğü, müzeyi tarihî II. Bayezit Köprüsü yanında tarif ediyor. <a href="https://sakarya.ktb.gov.tr/TR-340493/ali-fuat-pasa-kavay-i-milliye-muzesi.html" target="_blank" rel="noopener noreferrer">Kurum tarifi</a></p>'
        cards.append(f"""<article data-map="{mapdata}" data-province="{row['province']}" data-name="{safe(row['name']+' '+province+' '+row['district'])}">
        <small>{province} · {safe(row['district'])}</small><h2>{safe(row['name'])}</h2>
        <p class="tag">{status} · {safe(distance)}</p>{review_html}<p class="sub">Sınır: {safe(row['spatial_status'])} · {safe(row['id'])}</p>
        <div class="links"><button class="focus-map" type="button">Haritada karşılaştır</button><a href="{safe(row['evidence_url'])}" target="_blank" rel="noopener noreferrer">Kurum kaydı</a>
        <a href="https://www.wikidata.org/wiki/{safe(row['id'])}" target="_blank" rel="noopener noreferrer">Wikidata</a></div>
        </article>""")
    return """<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Türkiye Atlası · Özel pilot</title><style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;background:#f2f5f3;color:#182c25}
main{max-width:760px;margin:auto;padding:18px}header{background:#123c31;color:white;padding:24px;border-radius:18px}
h1{font-size:27px;margin:8px 0}header p{font-size:14px;line-height:1.55}small{font-size:12px;color:#52675d}
header small{color:#d0eee1}section{margin:18px 0}.controls{display:grid;grid-template-columns:1fr 1fr;gap:10px}
input,select{width:100%;min-width:0;border:1px solid #bccbc3;border-radius:12px;padding:13px;font:inherit;background:white;color:#182c25}input{grid-column:1/-1}
article{background:white;border:1px solid #dce5de;border-radius:15px;padding:16px;margin:10px 0}
h2{font-size:18px;margin:6px 0}.tag{font-size:13px;color:#895a08;background:#fff5de;padding:8px;border-radius:8px}
.sub{font-size:12px;color:#52675d}.links{display:flex;gap:10px;flex-wrap:wrap}button,a{padding:10px 12px;border:1px solid #c6d8cd;border-radius:9px;color:#146243;text-decoration:none;font-size:14px;background:transparent;font-family:inherit;cursor:pointer}
.map-panel{background:white;border:1px solid #dce5de;border-radius:15px;padding:12px;margin:12px 0}
.map-panel h2{margin:5px 0 8px}#plot{display:block;width:100%;height:auto;background:#e7eee9;border-radius:10px}
#map{height:340px;border-radius:10px;margin-top:10px} .map-legend{display:flex;flex-wrap:wrap;gap:12px;font-size:12px;margin:8px 0}
.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px}
.map-actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}.map-note{font-size:12px;line-height:1.5}
[hidden]{display:none!important}footer{font-size:12px;color:#52675d;line-height:1.5;padding:12px 0}
@media(prefers-color-scheme:dark){body{background:#121b17;color:#e4efe9}article,input,select,.map-panel{background:#203029;color:#e4efe9;border-color:#43564b}small,.sub,footer{color:#bccfc3}a,button{color:#9de1be;border-color:#52695d}}
</style><main><header><small>TÜRKİYE ATLASI · AŞAMA 2B</small><h1>Gezi · Müze adayları</h1>
<p>Özel inceleme önizlemesi. Yayın ve kesin konum onayı yoktur. Kurum sayfasındaki harita pini ile Wikidata karşılaştırılmıştır; giriş noktası doğrulanmamıştır.</p></header>
<section class="controls"><input id="q" type="search" placeholder="Müze veya ilçe ara" aria-label="Ara">
<select id="p" aria-label="İl"><option value="">Tüm iller</option><option value="41">Kocaeli</option><option value="54">Sakarya</option></select><span id="count" aria-live="polite"></span></section>
<section class="map-panel" id="map-panel"><h2>Konum karşılaştırması</h2>
<p id="map-title" class="map-note" aria-live="polite">Bir müzenin karşılaştırma düğmesine dokun.</p>
<div class="map-legend"><span><i class="dot" style="background:#2563eb"></i>Wikidata</span><span><i class="dot" style="background:#d97706"></i>Kurum referansı</span></div>
<svg id="plot" viewBox="0 0 320 205" role="img" aria-label="Koordinat karşılaştırma şeması"></svg>
<p class="map-note">Şema coğrafi koordinatlara göre ölçeklenir; sokak haritası veya giriş doğrulaması değildir. Kesikli çizgi iki pin arasındaki doğrusal farkı gösterir.</p>
<div class="map-actions"><button id="all-pins" type="button">Görünen tüm kayıtlar</button><button id="online-map" type="button">Çevrimiçi haritayı aç</button></div>
<p id="online-status" class="map-note">Çevrimiçi harita için internet gerekir. Yerel dosyada OpenStreetMap ayrı sekmede açılır.</p>
<div id="map" hidden aria-label="Etkileşimli harita"></div>
<div id="external-pins" class="map-actions"></div></section>
<div id="cards">"""+ "".join(cards)+"""</div><p id="empty" hidden>Eşleşen kayıt yok.</p>
<footer>Wikidata yapılandırılmış veri: CC0. Kurum bağlantıları yalnız inceleme kanıtıdır. Google puanları, fotoğraf ve açıklamalar aktarılmamıştır. Gerçek veri yayın kilidi kapalı.</footer></main>
<script>
const q=document.getElementById('q'),p=document.getElementById('p'),cards=[...document.querySelectorAll('article')];
const plot=document.getElementById('plot'),title=document.getElementById('map-title'),links=document.getElementById('external-pins'),online=document.getElementById('online-map'),status=document.getElementById('online-status');
let selected=null, map=null, layer=null, loading=false, active=[];
function node(tag,attrs,text){const n=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);if(text)n.textContent=text;return n}
function pinLink(label,point){const a=document.createElement('a');a.textContent=label;a.target='_blank';a.rel='noopener noreferrer';a.href='https://www.openstreetmap.org/?mlat='+point[0]+'&mlon='+point[1]+'#map=18/'+point[0]+'/'+point[1];links.append(a)}
function draw(){
  const visible=cards.filter(c=>!c.hidden);if(selected&&!visible.includes(selected))selected=null;
  active=(selected?[selected]:visible).map(c=>JSON.parse(c.dataset.map));
  plot.replaceChildren();links.replaceChildren();
  title.textContent=selected?active[0].name:active.length+' görünür kayıt · genel görünüm';
  if(!active.length){plot.append(node('text',{x:160,y:100,'text-anchor':'middle',fill:'#345047','font-size':12},'Görünen kayıt yok'));refreshMap();return}
  const pts=active.flatMap(r=>r.reference?[r.wiki,r.reference]:[r.wiki]);
  const lat0=pts.reduce((a,b)=>a+b[0],0)/pts.length, lon0=pts.reduce((a,b)=>a+b[1],0)/pts.length;
  const cos=Math.cos(lat0*Math.PI/180),xy=([lat,lon])=>[(lon-lon0)*111320*cos,(lat-lat0)*111320];
  const coords=pts.map(xy),xs=coords.map(x=>x[0]),ys=coords.map(x=>x[1]);
  const minx=Math.min(...xs),maxx=Math.max(...xs),miny=Math.min(...ys),maxy=Math.max(...ys);
  const scale=Math.min(264/Math.max(maxx-minx,40),145/Math.max(maxy-miny,40));
  const project=point=>{const [x,y]=xy(point);return [160+(x-(minx+maxx)/2)*scale,100-(y-(miny+maxy)/2)*scale]};
  for(let x=20;x<320;x+=28)plot.append(node('line',{x1:x,y1:8,x2:x,y2:182,stroke:'#d1ded6','stroke-width':0.6}));
  for(let y=14;y<183;y+=28)plot.append(node('line',{x1:8,y1:y,x2:312,y2:y,stroke:'#d1ded6','stroke-width':0.6}));
  plot.append(node('text',{x:300,y:18,'text-anchor':'middle',fill:'#345047','font-size':11},'↑ K'));
  for(const r of active){const [x,y]=project(r.wiki);if(r.reference){const [a,b]=project(r.reference);plot.append(node('line',{x1:x,y1:y,x2:a,y2:b,stroke:'#805d31','stroke-width':2,'stroke-dasharray':'4 3'}));plot.append(node('circle',{cx:a,cy:b,r:6,fill:'#d97706',stroke:'white','stroke-width':1.5}));}
    plot.append(node('circle',{cx:x,cy:y,r:5,fill:'#2563eb',stroke:'white','stroke-width':1.5}));}
  const length=80/scale;plot.append(node('line',{x1:12,y1:190,x2:92,y2:190,stroke:'#345047','stroke-width':2}));plot.append(node('text',{x:100,y:194,fill:'#345047','font-size':10},length>=1000?(length/1000).toFixed(1)+' km':Math.round(length)+' m'));
  if(selected){pinLink('Wikidata pinini aç',active[0].wiki);if(active[0].reference)pinLink('Kurum pinini aç',active[0].reference)}
  refreshMap();
}
function refreshMap(){if(!map)return;layer.clearLayers();const pts=[];for(const r of active){const add=(point,color,label)=>{pts.push(point);const marker=L.circleMarker(point,{radius:7,color,fillColor:color,fillOpacity:0.85,weight:2}).addTo(layer);const el=document.createElement('span');el.textContent=r.name+' · '+label;marker.bindPopup(el)};add(r.wiki,'#2563eb','Wikidata');if(r.reference){add(r.reference,'#d97706','Kurum referansı');L.polyline([r.wiki,r.reference],{color:'#805d31',dashArray:'5 5'}).addTo(layer)}}if(pts.length)map.fitBounds(pts,{padding:[24,24],maxZoom:18});}
function filter(){let n=0;const needle=q.value.toLocaleLowerCase('tr').trim();for(const c of cards){c.hidden=!(c.dataset.name.toLocaleLowerCase('tr').includes(needle)&&(!p.value||p.value===c.dataset.province));if(!c.hidden)n++}document.getElementById('count').textContent=n+' kayıt';document.getElementById('empty').hidden=n!==0;draw()}
for(const c of cards)c.querySelector('.focus-map').addEventListener('click',()=>{selected=c;draw();document.getElementById('map-panel').scrollIntoView({block:'start'})});
document.getElementById('all-pins').addEventListener('click',()=>{selected=null;draw()});
function loadResource(tag,props){return new Promise((resolve,reject)=>{const e=document.createElement(tag);Object.assign(e,props);e.onload=resolve;e.onerror=reject;document.head.append(e)})}
online.addEventListener('click',async()=>{
 if(!active.length)return;
 // OSM tile policy requires an identifiable web origin / referrer. Local files use the official map website.
 if(!['https:','http:'].includes(location.protocol)){const point=active[0].wiki;window.open('https://www.openstreetmap.org/?mlat='+point[0]+'&mlon='+point[1]+'#map=17/'+point[0]+'/'+point[1],'_blank','noopener,noreferrer');return}
 if(map||loading)return;loading=true;online.disabled=true;status.textContent='Harita yükleniyor…';
 try{await Promise.all([loadResource('link',{rel:'stylesheet',href:'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css',integrity:'sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=',crossOrigin:'anonymous'}),loadResource('script',{src:'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js',integrity:'sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=',crossOrigin:'anonymous'})]);document.getElementById('map').hidden=false;map=L.map('map').setView([40.7,30.1],10);layer=L.layerGroup().addTo(map);const tiles=L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'}).addTo(map);tiles.on('tileerror',()=>{status.textContent='Harita zemini yüklenemedi; pin şeması kullanılabilir.'});status.textContent='Canlı OpenStreetMap zemini · kesin konum onayı değildir.';refreshMap();map.invalidateSize();}catch(e){status.textContent='Çevrimiçi harita yüklenemedi. Şema ve kaynak bağlantıları kullanılabilir.';online.disabled=false;}finally{loading=false}
});
q.addEventListener('input',filter);p.addEventListener('change',filter);filter();
</script></html>"""

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ("tga","il","kocaeli","sakarya","response","evidence","output"):
        parser.add_argument(k,type=Path)
    parser.add_argument("--osm-dir",type=Path)
    a=parser.parse_args()
    spatial=TopografyaReview(a.tga,a.il,a.kocaeli,a.sakarya)
    raw=bounded(a.response,8*1024*1024)
    profile(raw,spatial) # same bounded parser and source review before preview
    doc=json.loads(raw.decode("utf-8"),object_pairs_hook=unique)
    evidence=json.loads(bounded(a.evidence,64*1024).decode("utf-8"),object_pairs_hook=unique)
    rows=evidence_rows(doc,evidence,spatial)
    from scripts.museum_location_review import WAYS, review
    for row in rows:
        extra={}
        qid=row["id"]
        if a.osm_dir is not None and qid in WAYS:
            extra["outline"]=review(row,bounded(a.osm_dir/(str(WAYS[qid])+".json"),2*1024*1024))
        if qid=="Q28136525":
            second=[40.77440723,30.40064514]
            extra["second_pin"]={"wiki_m":compare(row,second)[0],
                "reference_m":compare({"lat":row["reference_pin"][0],"lon":row["reference_pin"][1]},second)[0]}
        if qid=="Q20476230":
            extra["landmark"]=True
        row["location_review"]=extra
    if a.output.name!="pilot-review.html":
        raise ValueError("review_filename")
    a.output.write_text(render(rows),encoding="utf-8")
    print(json.dumps({"response_revision":revision(raw),"records":[{k:r[k] for k in ("id","revision","distance_m","pin_comparison","spatial_status","publication_approved","location_review")} for r in rows],"publication_approved":False},sort_keys=True))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
