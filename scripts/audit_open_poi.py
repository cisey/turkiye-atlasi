"""Read-only open POI coverage pilot. No raw POI export or venue verification."""
import argparse
import json
from collections import Counter
from pathlib import Path
from shapely import Point, STRtree
from scripts.audit_topografya import decode, blob, BLOBS, CODES

RELEASE="2026-11-18.0"
URI=f"s3://overturemaps-us-west-2/release/{RELEASE}/theme=places/type=place/*"
GROUPS={"food_and_drink":"food_and_drink","cultural_and_historic":"cultural_and_historic",
        "arts_and_entertainment":"arts_and_entertainment","sports_and_recreation":"sports_and_recreation",
        "travel_and_transportation":"travel_and_transportation"}
def profile(rows, provinces):
    tree=STRtree([g for _,g in provinces])
    stats={p["il_kodu"]:Counter() for p,g in provinces}
    cats={k:Counter() for k in stats}
    providers={k:Counter() for k in stats}
    licenses={k:Counter() for k in stats}
    seen=set()
    skipped=Counter()
    for sid,lon,lat,basic,hierarchy,status,confidence,name,sources in rows:
        if not sid or sid in seen:
            skipped["missing_or_duplicate_id"]+=1
            continue
        seen.add(sid)
        if lon is None or lat is None:
            skipped["missing_coordinate"]+=1
            continue
        hits=tree.query(Point(lon,lat),predicate="within")
        if len(hits)!=1:
            skipped["outside_or_ambiguous"]+=1
            continue
        code=provinces[int(hits[0])][0]["il_kodu"]
        s=stats[code]
        s["all"]+=1
        if status=="permanently_closed":
            s["permanently_closed"]+=1
            continue
        s["not_marked_permanently_closed"]+=1
        if not name or not name.strip():
            s["missing_name"]+=1
        if confidence is None:
            s["missing_confidence"]+=1
        elif confidence>=.8:
            s["confidence_ge_0_8"]+=1
        group=GROUPS.get(hierarchy[0] if hierarchy else None,"other_or_uncategorized")
        s[group]+=1
        cats[code][basic or "(missing)"]+=1
        if group=="food_and_drink":
            s["food_named"]+=bool(name and name.strip())
        src=sources or []
        roots=[r for r in src if r.get("property")==""]
        # Root-source and property-source counts are distinct; no license inferred.
        for key in {str(r.get("provider") or r.get("dataset") or "(missing)") for r in roots}:
            providers[code][key]+=1
        if any("foursquare" in str(r.get("provider") or r.get("dataset") or "").lower() for r in src):
            s["foursquare_source_any"]+=1
        if any("foursquare" in str(r.get("provider") or r.get("dataset") or "").lower() for r in roots):
            s["foursquare_root_source"]+=1
        for key in {str(r.get("license") or "(missing)") for r in src}:
            licenses[code][key]+=1
        if not src or any(not r.get("license") for r in src):
            s["missing_license_metadata"]+=1
    return {"release":RELEASE,"scope":"bbox candidate points strictly within pilot land polygons",
            "pilot":{k:{"counts":dict(stats[k]),"basic_categories":dict(cats[k].most_common(30)),
                        "root_sources":dict(providers[k]),"source_license_values":dict(licenses[k])} for k in stats},
            "skipped":dict(skipped),"publication_approved":False,"venue_identity_verified":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("il",type=Path)
    a=p.parse_args()
    raw=a.il.read_bytes()
    if blob(raw)!=BLOBS["il"]:
        raise ValueError("boundary_revision_changed")
    provinces=decode(raw,"il",CODES)
    if sorted(p["il_kodu"] for p,g in provinces)!=list(CODES):
        raise ValueError("province_scope")
    west=min(g.bounds[0] for _,g in provinces)
    south=min(g.bounds[1] for _,g in provinces)
    east=max(g.bounds[2] for _,g in provinces)
    north=max(g.bounds[3] for _,g in provinces)
    import duckdb
    with duckdb.connect(":memory:") as db:
        db.execute("INSTALL httpfs; LOAD httpfs; SET s3_region='us-west-2'; SET threads=2; SET memory_limit='512MB'; SET http_timeout=30; SET http_retries=1")
        rows=db.execute(f"""SELECT id,bbox.xmin,bbox.ymin,basic_category,taxonomy.hierarchy,
                  operating_status,confidence,names.primary,sources
                  FROM read_parquet('{URI}',hive_partitioning=true)
                  WHERE bbox.xmin BETWEEN ? AND ? AND bbox.ymin BETWEEN ? AND ?""",
                  [west,east,south,north]).fetchall()
    print(json.dumps(profile(rows,provinces),ensure_ascii=False,sort_keys=True))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
