"""Read-only TGA/Local Radar matching audit. No automatic publication or source mutation."""
import argparse,csv,difflib,hashlib,json,re,unicodedata
from collections import Counter,defaultdict
from pathlib import Path
SOURCE_URL="https://tga.gov.tr/kultur-ve-turizm-bakanligi-belgeli-konaklama-tesisleri"
def norm(s):
    s=unicodedata.normalize("NFKD",str(s or "").casefold().replace("ı","i"))
    return " ".join(re.findall(r"[a-z0-9]+","".join(c for c in s if not unicodedata.combining(c))))
def alias(s):
    words=norm(s).split()
    return " ".join("otel" if x in {"hotel","oteli","hoteli","otelleri"} else x for x in words)
def stars(s):
    m=re.fullmatch(r"([1-5]) yildizli",norm(s))
    return int(m.group(1)) if m else None
def kind(s):
    n=norm(s)
    if n in {"otel","hotel","butik otel","butik hotel","boutique hotel"}: return "hotel"
    if n in {"tatil koyu","resort","tatil beldesi"}: return "resort"
    if n in {"motel","apart otel","apart hotel","pansiyon","hostel","bungalov","dag evi","yayla evi","kamp","karavan","kamp karavan","kamp alani","kamping","ogretmenevi","misafirhane","sosyal tesis","uygulama oteli","termal otel","termal tesis","ozel konaklama","tiny house","ciftlik evi","kir evi","koy evi","kirsal konaklama","tatil evi","turizm amacli konut"}:return n
    return None
def official_kind(s):
    kinds={kind(part) for part in str(s or "").split(",")}
    if "hotel" in kinds:return "hotel"
    if "resort" in kinds:return "resort"
    return next(iter(kinds)) if len(kinds)==1 else None
def local_key(r):
    return (norm(r.get("İl") or r.get("province")),norm(r.get("İlçe") or r.get("district")),norm(r.get("Yer") or r.get("name")))
def official_key(r):
    return (norm(r["Sehir"]),norm(r["Ilce"]),norm(r["TesisAdi"]))
def source_type(r):
    return r.get("Tesis Türü") or r.get("Tür") or r.get("type") or ""
def evidence(r,score=None):
    return {"name":r["TesisAdi"],"province":r["Sehir"],"district":r["Ilce"],"type":r["TesisTur"],"certificate_type":r["BelgeTuru"],"certificate_no":r["BelgeNo"],"classification":r["TesisSinif"],"candidate_stars":stars(r["TesisSinif"]),"similarity":score,"source_url":SOURCE_URL,"snapshot_date":"2026-12-26","address_verified":False}
def evaluate(local,official):
    index=defaultdict(list); district_index=defaultdict(list)
    for r in official:
        k=official_key(r); index[k].append(r); district_index[k[:2]].append(r)
    local_counts=Counter(local_key(r) for r in local if kind(source_type(r)))
    result=[]
    for r in local:
        p,d,n=local_key(r); k=kind(source_type(r))
        item={"local_name":r.get("Yer") or r.get("name"),"local_province":r.get("İl") or r.get("province"),"local_district":r.get("İlçe") or r.get("district"),"local_type":source_type(r),"local_reported_stars":r.get("Otel Yıldızı") or r.get("stars"),"match_status":"unmatched","verified_stars":None,"publication_approved":False,"candidates":[],"review_required":True}
        result.append(item)
        if not k:
            item["match_status"]="excluded_category" if norm(source_type(r)) in {"diger","yurt","ogrenci yurdu","deprem cadirkenti","cadirkent","polisevi","polis evi"} else "unrecognized_type_review"; continue
        if not all((p,d,n)):
            item["match_status"]="missing_identity"; continue
        if local_counts[(p,d,n)]>1:
            item["match_status"]="duplicate_local";continue
        exact=index[(p,d,n)]
        if exact:
            item["candidates"]=[evidence(o,1.0) for o in exact]
            if len(exact)!=1:
                item["match_status"]="ambiguous_official"
            else:
                o=exact[0]
                ok=official_kind(o["TesisTur"])
                if k!=ok:
                    item["match_status"]="type_conflict"
                elif not o["BelgeNo"].strip():
                    item["match_status"]="missing_certificate"
                elif stars(o["TesisSinif"]) is None:
                    item["match_status"]="exact_no_single_star"
                elif k not in {"hotel","resort"}:
                    item["match_status"]="nonhotel_classification_review"
                else:
                    # Exact normalized name+province+district is strong but not address-confirmed.
                    item["match_status"]="exact_star_candidate"
            continue
        proposed=[]
        for o in district_index[(p,d)]:
            if official_kind(o["TesisTur"]) != k:continue
            on=official_key(o)[2]
            score=1.0 if alias(n)==alias(on) else difflib.SequenceMatcher(None,n,on,autojunk=False).ratio()
            if score>=.86:proposed.append((score,o))
        if proposed:
            proposed.sort(key=lambda x:(-x[0],x[1]["TesisAdi"],x[1]["BelgeNo"]))
            item["match_status"]="similar_name_review"
            item["candidates"]=[evidence(o,round(s,4)) for s,o in proposed[:3]]
    return result
def summary(result):
    counts=Counter(r["match_status"] for r in result)
    return {"total":len(result),"status_counts":dict(counts),"exact_star_candidates":counts["exact_star_candidate"],"verified_for_publication":0}
def private_output(path):
    resolved=path.resolve()
    if any((x/".git").exists() for x in (resolved,*resolved.parents)):
        raise SystemExit("Private review output must stay outside Git checkouts.")
    return resolved
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--official",required=True,type=Path);ap.add_argument("--output",required=True,type=Path)
    inputs=ap.add_mutually_exclusive_group(required=True);inputs.add_argument("--places",nargs="+",type=Path);inputs.add_argument("--inventory",type=Path)
    ap.add_argument("--completion-log",type=Path)
    a=ap.parse_args()
    a.output=private_output(a.output)
    if a.output.exists():raise SystemExit("Output exists; choose a new file.")
    source=a.official.read_bytes()
    with a.official.open(encoding="utf-8-sig",newline="") as fh:official=list(csv.DictReader(fh))
    assert {"TesisAdi","TesisTur","TesisSinif","BelgeTuru","BelgeNo","Sehir","Ilce"}<=set(official[0])
    if a.inventory:
        if not a.completion_log:raise SystemExit("Inventory requires the exact completion log.")
        from stage_converter import completion_paths,inventory_places
        completed=completion_paths(a.completion_log.read_text(encoding="utf-8").splitlines())
        paths=inventory_places(json.loads(a.inventory.read_text(encoding="utf-8-sig")),completed)
    else:paths=a.places
    places=[]
    for f in paths:
        if "_kismi" in f.parent.name.lower() or "kısmi" in f.parent.name.lower():raise SystemExit("Partial output not permitted: "+f.name)
        data=json.loads(f.read_text(encoding="utf-8-sig")); assert isinstance(data,list)
        places.extend(data)
    result=evaluate(places,official)
    report={"publication_approved":False,"reason":"Official export lacks address; local candidate review only, source republication rights unconfirmed.","official_source":SOURCE_URL,"official_export_sha256":hashlib.sha256(source).hexdigest(),"official_rows":len(official),"input_files":[str(f) for f in paths],"summary":summary(result),"records":result}
    a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report["summary"],ensure_ascii=True))
if __name__=="__main__":main()
