"""Pinned real boundary review for two provinces; synthetic venue tests only."""
import argparse
import json
from pathlib import Path
import tempfile
from collections import Counter
from shapely.geometry import mapping
from scripts.audit_topografya import BLOBS, CODES, blob, decode
from scripts.audit_district_reference import parse_candidate
from scripts.district_index import DistrictIndex, label
from scripts.geo_validation import BoundaryIndex
from scripts.source_ingestion import revision, dep, review_snapshot
from scripts.publication_policy import load_policy
from scripts.spatial_review import SpatialReview

TGA_REV="sha256:2279fb7da51f15a87af051a58641e9f4e6f1afd738b59ff182cdba5d76e296de"
EXPECTED={"41":12,"54":16}
REF_FIELDS={"province_code":"il_kodu","province_name":"il_adi",
            "district_id":"ilceler.ilce_kodu","district_name":"ilceler.ilce_adi"}

def bounded(path,limit=10*1024*1024):
    with Path(path).open("rb") as f:
        raw=f.read(limit+1)
    if not 0<len(raw)<=limit:
        raise ValueError("boundary_size")
    return raw

class PilotReference(DistrictIndex):
    def dependencies(self, rev, fields):
        if rev!=TGA_REV:
            raise ValueError("reference_revision_mismatch")
        return [dep("tga_district",rev,"raw."+REF_FIELDS[field]) for field in fields]

def match_boundaries(provinces, districts, rows):
    ref=PilotReference(rows)
    if Counter(p["il_kodu"] for p,g in provinces)!=Counter({"41":1,"54":1}):
        raise ValueError("province_scope")
    if Counter(r["province_code"] for r in rows)!=Counter(EXPECTED):
        raise ValueError("reference_scope")
    p_rows,d_rows=[],[]
    seen=set()
    osm_ids=set()
    for p,g in provinces:
        code=p["il_kodu"]
        if label(p["il_adi"])!=ref.provinces[code]:
            raise ValueError("province_label")
        p_rows.append({"id":code,"geometry":mapping(g)})
        if len(districts[code])!=EXPECTED[code]:
            raise ValueError("district_scope")
        for d,geom in districts[code]:
            if d["il_kodu"]!=code or label(d["il_adi"])!=ref.provinces[code]:
                raise ValueError("district_parent")
            osm_id=d["osm_id"]
            if type(osm_id) is not int or osm_id<=0 or osm_id in osm_ids:
                raise ValueError("district_osm_id")
            osm_ids.add(osm_id)
            found=ref.resolve(p["il_adi"],d["ilce_adi"])
            did=found["district_id"]
            if found["status"]!="exact" or did in seen:
                raise ValueError("district_label")
            seen.add(did)
            d_rows.append({"id":did,"parent_id":code,"geometry":mapping(geom)})
    if seen!=set(ref.districts):
        raise ValueError("district_coverage")
    return ref,BoundaryIndex(p_rows),BoundaryIndex(d_rows)

class TopografyaReview(SpatialReview):
    def __init__(self, tga_path, province_path, kocaeli_path, sakarya_path):
        tga=bounded(tga_path,1024*1024)
        if revision(tga)!=TGA_REV:
            raise ValueError("reference_revision_mismatch")
        raw={key:bounded(path) for key,path in
             (("il",province_path),("41",kocaeli_path),("54",sakarya_path))}
        for key,data in raw.items():
            if blob(data)!=BLOBS[key]:
                raise ValueError("boundary_revision_changed:"+key)
        rows=[r for r in parse_candidate(tga) if r["province_code"] in CODES]
        provinces=decode(raw["il"],"il",CODES)
        districts={key:decode(raw[key],"ilce") for key in CODES}
        self.reference,self.provinces,self.districts=match_boundaries(provinces,districts,rows)
        self.source="topografya"
        self.revisions={key:revision(data) for key,data in raw.items()}
        self.reference_revision=TGA_REV

    def boundary_dependencies(self):
        # All three snapshots participate in uniqueness / ambiguity decisions.
        return [dict(dep(self.source,self.revisions[key],"geometry"),file=file_id)
                for key,file_id in (("il","il"),("41","kocaeli"),("54","sakarya"))]

    def check(self, record, lineage, reference, ref_rev):
        if reference is not self.reference or ref_rev!=self.reference_revision:
            raise ValueError("spatial_reference_unverified")
        return super().check(record,lineage,reference,ref_rev)

def exercise(spatial,policy):
    # Representative points are generated for geometry checks, not real venues.
    rows=[]
    for did,geom in zip(spatial.districts.ids,spatial.districts.geoms):
        code,name=spatial.reference.districts[did]
        p=geom.representative_point()
        province={"41":"Kocaeli","54":"Sakarya"}[code]
        row={"id":"demo-"+str(len(rows)), "name":"Sentetik sınır testi", "city":province,
             "district":name,"lat":p.y,"lon":p.x,"tur":"Sentetik","gizli":"","onem":""}
        rows.append(row)
        rows.append(dict(row,id="demo-"+str(len(rows)),district=""))
    # Deliberately inconsistent province and district declarations.
    first=rows[0]
    wrong="Sakarya" if first["city"]=="Kocaeli" else "Kocaeli"
    rows.append(dict(first,id="demo-wrong-province",city=wrong,district=""))
    other=next(r for r in rows if r["city"]==first["city"] and r["district"] and r["district"]!=first["district"])
    rows.append(dict(first,id="demo-wrong-district",district=other["district"]))
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"synthetic.json"
        raw=json.dumps(rows,ensure_ascii=False).encode()
        path.write_bytes(raw)
        report=review_snapshot("gezi_main",path,revision(raw),spatial.reference,TGA_REV,{},
                               "sha256:"+"0"*64,policy,as_of="2026-12-13",spatial=spatial)
    counts=Counter(r["spatial_status"] for r in report["review_candidates"])
    rejected=Counter(r["reason"] for r in report["rejected"])
    if counts!=Counter({"spatial_match":28,"district_derived":28}) or rejected!=Counter({"province_mismatch":1,"district_mismatch":1}):
        raise ValueError("pilot_spatial_regression:"+str(dict(counts))+":"+str(dict(rejected)))
    if any(r["publication_approved"] or r["permission"]["publication_approved"] or r["permission"]["declared_permissions_pass"] for r in report["review_candidates"]):
        raise ValueError("pilot_permission_lock")
    for r in report["review_candidates"]:
        for field in ("province_code","district_id","district_name","lat","lon"):
            if {d["revision"] for d in r["lineage"][field] if d["source"]=="topografya"}!=set(spatial.revisions.values()):
                raise ValueError("boundary_lineage")
        if not any(d["source"]=="tga_district" for d in r["lineage"]["district_id"]):
            raise ValueError("reference_lineage")
    return {"source":"topografya:v2026.10.0","reference_revision":TGA_REV,
            "boundary_revisions":spatial.revisions,"districts":EXPECTED,
            "synthetic_rows":len(rows),"spatial":dict(counts),"rejected":dict(rejected),
            "permission_denied":len(report["review_candidates"]),"publication_approved":False}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("tga","il","kocaeli","sakarya","policy"):
        parser.add_argument(key,type=Path)
    a=parser.parse_args()
    spatial=TopografyaReview(a.tga,a.il,a.kocaeli,a.sakarya)
    print(json.dumps(exercise(spatial,load_policy(a.policy.read_bytes())),sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
