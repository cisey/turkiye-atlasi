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
                         distance_m=metres,pin_comparison=comparison,spatial_status=result["status"],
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
        cards.append(f"""<article data-province="{row['province']}" data-name="{safe(row['name']+' '+province+' '+row['district'])}">
        <small>{province} · {safe(row['district'])}</small><h2>{safe(row['name'])}</h2>
        <p class="tag">{status} · {safe(distance)}</p><p class="sub">Sınır: {safe(row['spatial_status'])} · {safe(row['id'])}</p>
        <div class="links"><a href="{safe(row['evidence_url'])}" target="_blank" rel="noopener noreferrer">Kurum kaydı</a>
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
.sub{font-size:12px;color:#52675d}.links{display:flex;gap:10px;flex-wrap:wrap}a{padding:10px 12px;border:1px solid #c6d8cd;border-radius:9px;color:#146243;text-decoration:none;font-size:14px}
[hidden]{display:none!important}footer{font-size:12px;color:#52675d;line-height:1.5;padding:12px 0}
@media(prefers-color-scheme:dark){body{background:#121b17;color:#e4efe9}article,input,select{background:#203029;color:#e4efe9;border-color:#43564b}small,.sub,footer{color:#bccfc3}a{color:#9de1be;border-color:#52695d}}
</style><main><header><small>TÜRKİYE ATLASI · AŞAMA 2B</small><h1>Gezi · Müze adayları</h1>
<p>Özel inceleme önizlemesi. Yayın ve kesin konum onayı yoktur. Kurum sayfasındaki harita pini ile Wikidata karşılaştırılmıştır; giriş noktası doğrulanmamıştır.</p></header>
<section class="controls"><input id="q" type="search" placeholder="Müze veya ilçe ara" aria-label="Ara">
<select id="p" aria-label="İl"><option value="">Tüm iller</option><option value="41">Kocaeli</option><option value="54">Sakarya</option></select><span id="count" aria-live="polite"></span></section>
<div id="cards">"""+ "".join(cards)+"""</div><p id="empty" hidden>Eşleşen kayıt yok.</p>
<footer>Wikidata yapılandırılmış veri: CC0. Kurum bağlantıları yalnız inceleme kanıtıdır. Google puanları, fotoğraf ve açıklamalar aktarılmamıştır. Gerçek veri yayın kilidi kapalı.</footer></main>
<script>
const q=document.getElementById('q'),p=document.getElementById('p'),cards=[...document.querySelectorAll('article')];
function filter(){let n=0;const needle=q.value.toLocaleLowerCase('tr').trim();for(const c of cards){c.hidden=!(c.dataset.name.toLocaleLowerCase('tr').includes(needle)&&(!p.value||p.value===c.dataset.province));if(!c.hidden)n++}document.getElementById('count').textContent=n+' kayıt';document.getElementById('empty').hidden=n!==0}
q.addEventListener('input',filter);p.addEventListener('change',filter);filter();
</script></html>"""

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ("tga","il","kocaeli","sakarya","response","evidence","output"):
        parser.add_argument(k,type=Path)
    a=parser.parse_args()
    spatial=TopografyaReview(a.tga,a.il,a.kocaeli,a.sakarya)
    raw=bounded(a.response,8*1024*1024)
    profile(raw,spatial) # same bounded parser and source review before preview
    doc=json.loads(raw.decode("utf-8"),object_pairs_hook=unique)
    evidence=json.loads(bounded(a.evidence,64*1024).decode("utf-8"),object_pairs_hook=unique)
    rows=evidence_rows(doc,evidence,spatial)
    if a.output.name!="pilot-review.html":
        raise ValueError("review_filename")
    a.output.write_text(render(rows),encoding="utf-8")
    print(json.dumps({"response_revision":revision(raw),"records":[{k:r[k] for k in ("id","revision","distance_m","pin_comparison","spatial_status","publication_approved")} for r in rows],"publication_approved":False},sort_keys=True))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
