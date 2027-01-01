"""Convert explicitly selected Local Radar JSON into PRIVATE review-only province bundles.
Never edits input files or creates an approved feed. No public ratings, reviews or guessed pins."""
import argparse,hashlib,json,math,re,unicodedata
from pathlib import Path
from collections import defaultdict,Counter
from urllib.parse import urlparse,unquote
def norm(v):
    n=unicodedata.normalize("NFKD",str(v or "").casefold().replace("ı","i"))
    return " ".join(re.findall(r"[a-z0-9]+","".join(c for c in n if not unicodedata.combining(c))))
KINDS={
"otel":"otel","hotel":"otel","uygulama oteli":"otel","termal otel":"otel","motel":"motel","apart":"apart","apart otel":"apart","apart hotel":"apart","butik otel":"butik","butik hotel":"butik","tatil koyu":"tatil_koyu","resort":"tatil_koyu","pansiyon":"pansiyon","hostel":"hostel","ogretmenevi":"ogretmenevi","ogretmen evi":"ogretmenevi","misafirhane":"misafirhane","sosyal tesis":"sosyal_tesis","bungalov":"bungalov","dag evi":"dag_evi","kamp":"kamp","kamping":"kamp","kamp alani":"kamp","karavan":"karavan","karavan parki":"karavan"}
EXCLUDED={"diger","yurt","ogrenci yurdu","deprem cadirkenti","cadirkent","polisevi","polis evi"}
SUSPICIOUS=re.compile(r"\b(yurt|cadirkent|deprem|polisevi|polis evi|lokanta|lahmacun|restoran|restaurant|kafeterya|cafe|kahvehane|kahvehanesi)\b")
def exact_path(p):return str(Path(p).resolve()).casefold()
def completion_paths(log_lines):
    """Only success + explicit output path for currently named province/district."""
    current=None;completed=False; result={}
    for line in log_lines:
        m=re.search(r"━+\s*(.+?)\s+\(([^()]+)\)\s+taraması başlıyor",line)
        if m:current=(m.group(2),m.group(1));completed=False;continue
        if current and "KISMİ" in line.upper():completed=False
        if current and " bitti:" in line:
            # match the district printed in the completion event.
            x=re.search(r"\]\s*(.+?)\s+bitti:",line)
            completed=bool(x and norm(x.group(1))==norm(current[1]))
        if current and completed and "Konaklama yerel çıktısı:" in line:
            p=line.split("Konaklama yerel çıktısı:",1)[1].strip()
            result[exact_path(p)]=current;completed=False
    return result
def allowed_districts(provinces,food):
    pmap={norm(obj["name"]):(code,obj["name"],{norm(v):v for v in obj["districts"]}) for code,obj in provinces.items()}
    foodset={(norm(x["il"]),norm(x["ilce"])) for x in food["rehberler"] if x.get("il") and x.get("ilce")}
    return pmap,foodset
def coord(a,b):
    if isinstance(a,bool) or isinstance(b,bool):return None
    try:x,y=float(a),float(b)
    except (ValueError,TypeError):return None
    return {"lat":x,"lon":y} if math.isfinite(x) and math.isfinite(y) and 35.5<=x<=42.2 and 25.5<=y<=45.0 else None
def source_link(v):
    s=str(v or "").strip();p=urlparse(s)
    if p.scheme!="https" or p.username or p.password or p.hostname not in {"www.google.com","maps.google.com","google.com","www.google.com.tr","maps.app.goo.gl"}:return None
    # Do not store query tracking/authuser in the staged link.
    return p._replace(query="",fragment="").geturl()
def identity(link,name,province,district,candidate):
    if link:
        m=re.search(r"!1s(0x[0-9a-f]+:0x[0-9a-f]+)(?:!|$)",unquote(link),re.I)
        if m:return "gmap:"+m.group(1).lower(),"google_place_id"
        m=re.search(r"!16s([^!/?]+)",unquote(link))
        if m:return "gmap:"+hashlib.sha256(m.group(1).encode()).hexdigest()[:24],"google_entity_hash"
    return "pending:"+hashlib.sha256(json.dumps([norm(province),norm(district),norm(name),candidate],sort_keys=True,ensure_ascii=True).encode()).hexdigest()[:24],"provisional_identity"
def convert(rows,pmap,foodset,star_index=None):
    staged=[]; review=[]; stats=Counter()
    star_index=star_index or {}
    for r in rows:
        name=str(r.get("Yer") or r.get("name") or "").strip(); p=norm(r.get("İl") or r.get("province")); d=norm(r.get("İlçe") or r.get("district")); raw_type=norm(r.get("Tesis Türü") or r.get("Tür") or r.get("type"))
        detail={"name":name,"province_input":r.get("İl") or r.get("province"),"district_input":r.get("İlçe") or r.get("district"),"type_input":r.get("Tesis Türü") or r.get("Tür") or r.get("type")}
        reason=None
        if raw_type in EXCLUDED:reason="excluded_category"
        elif not name or not p or not d or p not in pmap or d not in pmap[p][2]:reason="missing_or_unknown_location"
        elif (p,d) not in foodset:reason="outside_food_atlas_scope"
        elif not KINDS.get(raw_type):reason="unknown_type_review"
        elif SUSPICIOUS.search(norm(name)):reason="name_requires_review"
        if reason:
            stats[reason]+=1;review.append(dict(detail,reason=reason));continue
        code,province,ds=pmap[p];district=ds[d]
        c=coord(r.get("Enlem",r.get("lat")),r.get("Boylam",r.get("lon")))
        link=source_link(r.get("Harita Linki") or r.get("source_url"))
        id,identity_status=identity(link,name,province,district,c)
        address=str(r.get("Adres") or r.get("Adres2") or r.get("address") or "").strip()
        st=star_index.get((p,d,norm(name)))
        evidence=st["candidates"] if st and st.get("match_status")=="exact_star_candidate" else []
        item={"source_id":id,"name":name,"province":province,"district":district,"type":KINDS[raw_type],
              "review_status":"pending","reuse_approved":False,"source_url":link,"source_license":"unverified",
              "location_status":"unknown","lat":None,"lon":None,"official_stars":None,"address":None,
              "review":{"candidate_point":c,"candidate_address":address or None,"source_identity_status":identity_status,
                        "raw_type":detail["type_input"],"official_star_candidates":evidence,
                        "reasons":["rights_not_verified","pin_not_verified","identity_review_required"]}}
        staged.append((code,item))
    ids=Counter(r["source_id"] for _,r in staged)
    result=defaultdict(list)
    for code,r in staged:
        if ids[r["source_id"]]>1:
            stats["duplicate_source_identity"]+=1;review.append({"name":r["name"],"province_input":r["province"],"district_input":r["district"],"type_input":r["type"],"source_id":r["source_id"],"reason":"duplicate_source_identity"});continue
        stats["staged_pending"]+=1; result[code].append(r)
    return result,review,stats
def private_output(path):
    resolved=path.resolve()
    if any((x/".git").exists() for x in (resolved,*resolved.parents)):
        raise SystemExit("Private review output must stay outside Git checkouts.")
    return resolved
def inventory_places(doc,completed):
    if not isinstance(doc,dict) or doc.get("format")!="konaklama-completed-private-inventory-v1" or doc.get("publication_approved") is not False or not isinstance(doc.get("files"),list) or not 1<=len(doc["files"])<=1000:
        raise SystemExit("Expected nonempty private completed inventory.")
    if doc.get("ready_file_count")!=len(doc["files"]):
        raise SystemExit("Inventory count mismatch.")
    paths=[];seen=set()
    for item in doc["files"]:
        if not isinstance(item,dict) or not isinstance(item.get("file"),str) or not isinstance(item.get("bytes"),int) or isinstance(item["bytes"],bool):
            raise SystemExit("Invalid inventory file entry.")
        path=Path(item["file"])
        if not path.is_absolute() or not path.name.endswith("_places.json"):
            raise SystemExit("Invalid inventory source filename.")
        path=path.resolve();key=exact_path(path.parent)
        if key in seen or key not in completed or "kismi" in norm(path.parent.name+" "+path.name):
            raise SystemExit("Inventory directory lacks unique completion evidence.")
        pp,dd=completed[key]
        if (norm(item.get("province")),norm(item.get("district")))!=(norm(pp),norm(dd)):
            raise SystemExit("Inventory district disagrees with log.")
        matches=[f.resolve() for f in path.parent.glob("*_places.json") if f.is_file()]
        if matches!=[path] or path.stat().st_size!=item["bytes"]:
            raise SystemExit("Inventory source file absent, ambiguous, or changed.")
        seen.add(key);paths.append(path)
    return paths
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--provinces",type=Path,required=True);ap.add_argument("--food-districts",type=Path,required=True)
    inputs=ap.add_mutually_exclusive_group(required=True);inputs.add_argument("--places",type=Path,nargs="+");inputs.add_argument("--inventory",type=Path)
    ap.add_argument("--output",type=Path,required=True);ap.add_argument("--official-review",type=Path)
    group=ap.add_mutually_exclusive_group(required=True);group.add_argument("--completion-log",type=Path);group.add_argument("--historical-pilot",action="store_true")
    a=ap.parse_args()
    a.output=private_output(a.output)
    if a.output.exists():raise SystemExit("Choose a new private output directory.")
    pmap,foodset=allowed_districts(json.loads(a.provinces.read_text(encoding="utf-8-sig")),json.loads(a.food_districts.read_text(encoding="utf-8-sig")))
    completed=completion_paths(a.completion_log.read_text(encoding="utf-8").splitlines()) if a.completion_log else {}
    if a.inventory:
        if not a.completion_log:raise SystemExit("Inventory requires the exact completion log, not historical pilot mode.")
        paths=inventory_places(json.loads(a.inventory.read_text(encoding="utf-8-sig")),completed)
    else:paths=a.places
    rows=[]; input_meta=[]; seen_districts=set()
    for path in paths:
        if "kismi" in norm(path.parent.name+" "+path.name):raise SystemExit("Partial input rejected: "+path.name)
        identity_key=exact_path(path.parent)
        if not a.historical_pilot and identity_key not in completed:raise SystemExit("No completed log event for exact directory: "+path.parent.name)
        raw=path.read_bytes();data=json.loads(raw)
        assert isinstance(data,list)
        place_keys={(norm(r.get("İl") or r.get("province")),norm(r.get("İlçe") or r.get("district"))) for r in data}
        place_keys.discard(("",""))
        if len(place_keys)>1:raise SystemExit("Mixed or invalid district file: "+path.name)
        if identity_key in completed:
            pp,dd=completed[identity_key]
            expected=(norm(pp),norm(dd))
            if place_keys and place_keys!={expected}:raise SystemExit("Row district disagrees with completion log: "+path.name)
        elif place_keys:expected=next(iter(place_keys))
        else:expected=None
        if expected is not None:
            if expected in seen_districts:raise SystemExit("More than one output for district: "+str(expected))
            seen_districts.add(expected)
        input_meta.append({"file":path.name,"directory":path.parent.name,"sha256":hashlib.sha256(raw).hexdigest(),"rows":len(data),"completion_evidence":"completed_exact_log_output" if identity_key in completed else "historical_pilot_review_only","province_district_key":expected})
        rows.extend(data)
    star_index={}
    if a.official_review:
        d=json.loads(a.official_review.read_text(encoding="utf-8"))
        if d.get("publication_approved") is not False:raise SystemExit("Expected private review report")
        for r in d["records"]:star_index[(norm(r["local_province"]),norm(r["local_district"]),norm(r["local_name"]))]=r
    groups,review,stats=convert(rows,pmap,foodset,star_index)
    snapshot=hashlib.sha256(json.dumps(sorted(input_meta,key=lambda r:r["sha256"]),sort_keys=True,separators=(",",":")).encode()).hexdigest()
    a.output.mkdir(parents=True)
    parts={}
    for code,records in sorted(groups.items()):
        province=records[0]["province"];doc={"format":"konaklama-atlas-staging-province-v1","publication_approved":False,"source_revision":None,"source_snapshot_sha256":snapshot,
         "province_code":code,"province":province,"records":records}
        f=a.output/f"konaklama-{code}.json";f.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        parts[province]={"code":code,"records":len(records),"sha256":hashlib.sha256(f.read_bytes()).hexdigest()}
    report={"format":"konaklama-atlas-staging-review-v1","publication_approved":False,"source_snapshot_sha256":snapshot,"input_files":input_meta,"total":len(rows),"status_counts":dict(stats),"parts":parts,"review_queue":review}
    (a.output/"review.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    assert sum(stats.values())==len(rows)
    print(json.dumps({"inputs":len(input_meta),"records":len(rows),"counts":dict(stats),"parts":parts,"publication_approved":False},ensure_ascii=True))
if __name__=="__main__":main()
