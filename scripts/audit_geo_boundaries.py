"""Read-only full/simplified geometry audit; no automatic parent or alias assignment."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from shapely import STRtree
from scripts.geo_validation import polygon
from scripts.district_index import label
from scripts.audit_district_reference import parse_candidate, unique_object

def profile(raw, level):
    doc = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_object)
    if doc.get("type") != "FeatureCollection":
        raise ValueError("feature_collection")
    # Legacy GeoJSON may explicitly declare its WGS84 longitude/latitude CRS.
    crs = doc.get("crs")
    allowed = {"urn:ogc:def:crs:OGC:1.3:CRS84", "OGC:CRS84", "urn:ogc:def:crs:EPSG::4326", "EPSG:4326"}
    if crs is not None and (not isinstance(crs, dict) or crs.get("type") != "name" or not isinstance(crs.get("properties"), dict) or crs["properties"].get("name") not in allowed):
        raise ValueError("unsupported_crs")
    features = doc["features"]
    if not isinstance(features, list) or not features:
        raise ValueError("features")
    ids, valid, errors = set(), [], Counter()
    for f in features:
        p = f["properties"]
        sid = p["shapeID"]
        if not isinstance(sid, str) or not sid or sid in ids or p["shapeGroup"] != "TUR" or p["shapeType"] != level:
            raise ValueError("invalid_feature_identity")
        ids.add(sid)
        name = label(p["shapeName"])
        try:
            g = polygon(f["geometry"])
        except ValueError as exc:
            errors[str(exc)] += 1
            continue
        valid.append((sid, name, g))
    return valid, ids, dict(features=len(ids), valid=len(valid), errors=dict(errors),
                            sha256=hashlib.sha256(raw).hexdigest(), crs=crs)

def parent_report(provinces, districts, reference):
    if not provinces:
        raise ValueError("no_valid_provinces")
    tree = STRtree([r[2] for r in provinces])
    province_codes = {}
    for r in reference:
        province_codes.setdefault(label(r["province_name"]),set()).add(r["province_code"])
    refs = {(r["province_code"],label(r["district_name"])) for r in reference}
    counts, matched = Counter(), Counter()
    for _, name, geom in districts:
        # Exact covers only. Representative point provides a diagnostic, never assignment.
        covering = tree.query(geom, predicate="covered_by")
        if len(covering) != 1:
            hits = tree.query(geom.representative_point(), predicate="within")
            counts["multiple_cover" if len(covering)>1 else
                   "representative_only" if len(hits)==1 else "no_unique_parent"] += 1
            continue
        _, pname, _ = provinces[int(covering[0])]
        codes = province_codes.get(pname,set())
        if len(codes)!=1:
            counts["province_label_unmatched"] += 1
            continue
        key = (next(iter(codes)),name)
        if key not in refs:
            counts["district_label_unmatched"] += 1
            continue
        matched[key] += 1
        counts["cover_and_exact_label_candidate"] += 1
    counts["unique_reference_candidates"] = sum(n==1 for n in matched.values())
    counts["duplicate_reference_candidates"] = sum(n for n in matched.values() if n>1)
    return dict(counts, reference_count=len(refs), approved=False)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("tga","adm1","adm2","simplified"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    tga=args.tga.read_bytes()
    if hashlib.sha256(tga).hexdigest()!="2279fb7da51f15a87af051a58641e9f4e6f1afd738b59ff182cdba5d76e296de":
        raise ValueError("tga_revision_changed")
    ref=parse_candidate(tga)
    p, _, pr=profile(args.adm1.read_bytes(),"ADM1")
    d, ids, dr=profile(args.adm2.read_bytes(),"ADM2")
    s, sids, sr=profile(args.simplified.read_bytes(),"ADM2")
    print(json.dumps({"adm1":pr,"adm2":dr,"simplified":sr,
                      "full_only_ids":len(ids-sids),"simplified_only_ids":len(sids-ids),
                      "parent_diagnostics":parent_report(p,d,ref),
                      "publication_approved":False},sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
