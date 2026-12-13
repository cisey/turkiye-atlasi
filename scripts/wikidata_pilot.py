"""Small read-only Wikidata museum-candidate pilot. No site output or permission grant."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
from scripts.source_ingestion import revision, clean, coordinates
from scripts.publication_policy import unique
from scripts.geo_validation import validate_location
from scripts.topografya_review import TopografyaReview

# Discovery hints only, from Gezi Atlası d90b364b...; no name or coordinate copied.
CANDIDATES={
    "41":("Q5237722","Q6009286","Q106114079","Q27890315","Q28197519",
          "Q106624186","Q106858914","Q108802041","Q101265669","Q104669707",
          "Q132681939","Q118955894","Q132681828","Q132681829","Q132681998"),
    "54":("Q6047922","Q28136525","Q20476230")
}
EXPECTED={qid:code for code,ids in CANDIDATES.items() for qid in ids}
LICENSE="https://www.wikidata.org/wiki/Wikidata:Licensing"

def best_claims(entity,prop):
    root=entity.get("claims",{})
    if not isinstance(root,dict):
        raise ValueError("claim_shape")
    claims=root.get(prop,[])
    if not isinstance(claims,list) or any(not isinstance(c,dict) or c.get("rank") not in ("preferred","normal","deprecated") for c in claims):
        raise ValueError("claim_shape")
    preferred=[c for c in claims if c["rank"]=="preferred"]
    return preferred or [c for c in claims if c["rank"]=="normal"]

def values(entity,prop):
    result=[]
    for c in best_claims(entity,prop):
        snak=c.get("mainsnak")
        if not isinstance(snak,dict) or snak.get("snaktype")!="value":
            raise ValueError("claim_unknown")
        value=snak.get("datavalue")
        if not isinstance(value,dict) or "value" not in value:
            raise ValueError("claim_shape")
        result.append(value["value"])
    return result

def read_entity(qid,e):
    if not isinstance(e,dict) or e.get("id")!=qid or e.get("type")!="item" or "missing" in e:
        raise ValueError("entity_missing_or_redirect")
    rev=e.get("lastrevid")
    if type(rev) is not int or rev<=0:
        raise ValueError("entity_revision")
    labels=e.get("labels",{})
    if not isinstance(labels,dict):
        raise ValueError("turkish_label_missing")
    label=labels.get("tr",{})
    if not isinstance(label,dict) or label.get("language")!="tr":
        raise ValueError("turkish_label_missing")
    name=clean(label.get("value"))
    coords=values(e,"P625")
    if not coords:
        raise ValueError("coordinate_missing")
    points=set()
    for v in coords:
        if not isinstance(v,dict) or v.get("globe") not in ("http://www.wikidata.org/entity/Q2","https://www.wikidata.org/entity/Q2"):
            raise ValueError("coordinate_globe")
        points.add(coordinates(v.get("latitude"),v.get("longitude")))
    if len(points)!=1:
        raise ValueError("coordinate_conflict")
    types=values(e,"P31")
    if not types or any(not isinstance(v,dict) or not isinstance(v.get("id"),str) or not re.fullmatch(r"Q[1-9][0-9]*",v["id"]) for v in types):
        raise ValueError("instance_type_missing")
    lat,lon=next(iter(points))
    return {"id":qid,"revision":rev,"name":name,"lat":lat,"lon":lon,
            "instance_of":sorted({v["id"] for v in types})}

def profile(raw, spatial):
    if not isinstance(raw,bytes) or not 0<len(raw)<=8*1024*1024:
        raise ValueError("response_size")
    def reject_constant(value):
        raise ValueError("nonfinite_json")
    doc=json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=reject_constant)
    if not isinstance(doc,dict) or "error" in doc or not isinstance(doc.get("entities"),dict):
        raise ValueError("response_shape")
    if set(doc["entities"])-set(EXPECTED):
        raise ValueError("unexpected_entity")
    summary={code:Counter() for code in CANDIDATES}
    audit=[]
    for qid,code in EXPECTED.items():
        counts=summary[code]
        counts["requested"]+=1
        try:
            row=read_entity(qid,doc["entities"].get(qid))
        except ValueError as exc:
            counts[str(exc)]+=1
            audit.append({"id":qid,"expected_province":code,"status":str(exc)})
            continue
        result=validate_location(spatial.provinces,spatial.districts,row["lat"],row["lon"],code,
                                 review_distance_m=80)
        status=result["status"]
        if status=="district_missing":
            status="spatial_candidate"
        counts[status]+=1
        # Audit only: no names, raw points or public cards written.
        audit.append({"id":qid,"entity_revision":row["revision"],"expected_province":code,
                      "status":status,"instance_of":row["instance_of"],
                      "venue_identity_verified":False,"publication_approved":False})
    return {"source":"wikidata","license_reference":LICENSE,"structured_data_license":"CC0-1.0",
            "response_revision":revision(raw),"boundary_revisions":spatial.revisions,
            "reference_revision":spatial.reference_revision,
            "summary":{k:dict(v) for k,v in summary.items()},"audit":audit,
            "category":"gezi_museum_candidates","category_verified":False,
            "venue_identity_verified":False,"publication_approved":False,"published_records":0}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for field in ("tga","il","kocaeli","sakarya","response"):
        p.add_argument(field,type=Path)
    a=p.parse_args()
    spatial=TopografyaReview(a.tga,a.il,a.kocaeli,a.sakarya)
    with a.response.open("rb") as stream:
        report=profile(stream.read(8*1024*1024+1),spatial)
    print(json.dumps(report,sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
