"""Read-only Overture pilot; profile administrative parent and area availability."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from scripts.audit_district_reference import parse_candidate
from scripts.district_index import label

RELEASE="2026-11-18.0"
BASE=f"s3://overturemaps-us-west-2/release/{RELEASE}/theme=divisions"
REGIONS=("TR-41","TR-54")
def report(divisions, areas, ref):
    out={}
    for region in REGIONS:
        code=region[-2:]
        expected={label(r["district_name"]) for r in ref if r["province_code"]==code}
        ps=[r for r in divisions if r[2]==region and r[3]=="region"]
        ds=[r for r in divisions if r[2]==region and r[3]=="county"]
        parents={r[0] for r in ps}
        names=Counter(label(r[1]) for r in ds)
        keys={r[0] for r in ds}
        a=[r for r in areas if r[0] in keys]
        land=Counter(r[0] for r in a if r[1] is True)
        territorial=Counter(r[0] for r in a if r[2] is True)
        out[code]={"province_count":len(ps),"district_count":len(ds),
                   "exact_names":len(names.keys() & expected),
                   "missing":sorted(expected-names.keys()),"extra":sorted(names.keys()-expected),
                   "duplicate_names":sum(n-1 for n in names.values()),
                   "direct_parent_count":sum(r[4] in parents for r in ds),
                   "with_land_area":len(land),"with_territorial_area":len(territorial),
                   "duplicate_land_area":sum(n>1 for n in land.values()),
                   "duplicate_territorial_area":sum(n>1 for n in territorial.values())}
    return {"release":RELEASE,"pilot":out,"geometry_verified":False,"publication_approved":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("tga",type=Path)
    a=p.parse_args()
    tga=a.tga.read_bytes()
    if hashlib.sha256(tga).hexdigest()!="2279fb7da51f15a87af051a58641e9f4e6f1afd738b59ff182cdba5d76e296de":
        raise ValueError("tga_revision_changed")
    import duckdb
    with duckdb.connect(":memory:") as db:
        db.execute("INSTALL httpfs; LOAD httpfs; SET s3_region='us-west-2'; SET threads=2; SET memory_limit='512MB'; SET http_timeout=30; SET http_retries=1")
        scope="country='TR' AND region IN ('TR-41','TR-54') AND subtype IN ('region','county')"
        ds=db.execute(f"SELECT id,names.primary,region,subtype,parent_division_id FROM read_parquet('{BASE}/type=division/*',hive_partitioning=true) WHERE {scope}").fetchall()
        areas=db.execute(f"SELECT division_id,is_land,is_territorial FROM read_parquet('{BASE}/type=division_area/*',hive_partitioning=true) WHERE {scope}").fetchall()
    print(json.dumps(report(ds,areas,parse_candidate(tga)),ensure_ascii=False,sort_keys=True))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
