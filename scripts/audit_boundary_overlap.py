"""Equal-area overlap diagnostics, not a boundary approval or identity mapping."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from pyproj import Transformer
from shapely import STRtree
from shapely.ops import transform
from scripts.audit_geo_boundaries import profile
from scripts.audit_district_reference import parse_candidate
from scripts.district_index import label

HASHES = {
    "tga": "2279fb7da51f15a87af051a58641e9f4e6f1afd738b59ff182cdba5d76e296de",
    "adm1": "7f2bd35a9229932f484e1fd4a630073b502a2342b7037ed48c78efa95111f938",
    "adm2": "ff8e715d65c041e2ba82f387570d844f4cf6c4de412b1b9d93de868bc3c21dbb",
}

def project(geom):
    # EPSG:6933 is an equal-area projection in metres, not degree-squared area.
    result = transform(Transformer.from_crs(4326, 6933, always_xy=True).transform, geom)
    if result.is_empty or not result.is_valid or not result.area > 0:
        raise ValueError("projected_geometry_invalid")
    return result

def bucket(ratio):
    if ratio >= .9999: return "ge_99_99"
    if ratio >= .999: return "99_9_to_99_99"
    if ratio >= .99: return "99_to_99_9"
    if ratio >= .95: return "95_to_99"
    return "lt_95"

def diagnose(provinces, districts, reference):
    if not provinces:
        raise ValueError("empty_provinces")
    pcodes = {}
    for r in reference:
        pcodes.setdefault(label(r["province_name"]), set()).add(r["province_code"])
    refs = {(r["province_code"], label(r["district_name"])) for r in reference}
    tree = STRtree([r[2] for r in provinces])
    projected = [project(r[2]) for r in provinces]
    ptree = STRtree(projected)
    counts, ratios, name_status, paired = Counter(), Counter(), Counter(), Counter()
    details = []
    for sid, name, geom in districts:
        covers = tree.query(geom, predicate="covered_by")
        hits = tree.query(geom.representative_point(), predicate="within")
        # Reproduce the prior strict diagnostic, then quantify the rest separately.
        if len(covers) == 1:
            code = pcodes.get(provinces[int(covers[0])][1], set())
            if len(code) == 1 and (next(iter(code)), name) in refs:
                counts["strict_candidate"] += 1
                continue
        counts["review"] += 1
        g = project(geom)
        areas = []
        for i in ptree.query(g, predicate="intersects"):
            i = int(i)
            ratio = min(1., g.intersection(projected[i]).area / g.area)
            if ratio > 0:
                areas.append((ratio, i))
        areas.sort(key=lambda x: (-x[0], provinces[x[1]][0]))
        if not areas:
            counts["no_positive_overlap"] += 1
            continue
        best, i = areas[0]
        runnerup = areas[1][0] if len(areas)>1 else 0.
        ratios[bucket(best)] += 1
        codes = pcodes.get(provinces[i][1], set())
        if len(codes) != 1:
            status = "province_name_unmatched"
        elif (next(iter(codes)), name) not in refs:
            status = "district_name_unmatched"
        else:
            status = "exact_label"
        name_status[status] += 1
        paired[bucket(best)+":"+status] += 1
        rep_agrees = len(hits)==1 and int(hits[0])==i
        if not rep_agrees:
            counts["representative_disagrees_or_ambiguous"] += 1
        if runnerup >= .01:
            counts["second_province_ge_1pct"] += 1
        if best >= .999 and status == "exact_label" and rep_agrees and runnerup < .001:
            counts["high_overlap_exact_label_review"] += 1
        details.append({"shape_id":sid,"province_shape_id":provinces[i][0],
                        "overlap_pct":round(best*100,6),"second_pct":round(runnerup*100,6),
                        "outside_best_km2":round((1-best)*g.area/1e6,6),
                        "label_status":status,"representative_agrees":rep_agrees})
    return {"counts":dict(counts),"review_overlap_buckets":dict(ratios),
            "review_label_status":dict(name_status),"joint_buckets":dict(paired),
            "details":details,"projection":"EPSG:6933","publication_approved":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--details-out", type=Path, help="Optional local diagnostic JSON; not for publication. Refuses overwrite.")
    for name in HASHES:
        p.add_argument(name,type=Path)
    args=p.parse_args()
    data={name:getattr(args,name).read_bytes() for name in HASHES}
    for name, raw in data.items():
        if hashlib.sha256(raw).hexdigest()!=HASHES[name]:
            raise ValueError("revision_changed:"+name)
    provinces,_,pr=profile(data["adm1"],"ADM1")
    districts,_,dr=profile(data["adm2"],"ADM2")
    if pr["valid"]!=81 or dr["valid"]!=973 or pr["errors"] or dr["errors"]:
        raise ValueError("unexpected_geometry_scope")
    result=diagnose(provinces,districts,parse_candidate(data["tga"]))
    # Aggregate-only by default; optional local review file is never uploaded by CI.
    details = result.pop("details")
    if args.details_out is not None:
        with args.details_out.open("x", encoding="utf-8") as out:
            json.dump({"publication_approved": False, "source_sha256": HASHES, "details": details}, out, ensure_ascii=False, indent=2)
            out.write("\n")
    print(json.dumps(result,sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
