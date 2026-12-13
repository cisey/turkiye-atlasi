"""Compare independent district labels and profile boundary candidates; no export."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from scripts.audit_district_reference import parse_candidate, unique_object
from scripts.district_index import label

def read_json(raw):
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_object)

def independent_keys(raw):
    obj = read_json(raw)
    if isinstance(obj, dict):
        obj = obj.get("data")
    if not isinstance(obj, list) or not obj:
        raise ValueError("independent_shape")
    keys = set()
    for row in obj:
        p = row["provinceId"]
        if type(p) is not int or not 1 <= p <= 81:
            raise ValueError("independent_province")
        key = (f"{p:02d}", label(row["name"]))
        if key in keys:
            raise ValueError("independent_duplicate")
        keys.add(key)
    return keys

def compare(tga, other):
    rows = parse_candidate(tga)
    left = {(r["province_code"], label(r["district_name"])) for r in rows}
    right = independent_keys(other)
    return dict(tga_count=len(left), other_count=len(right), exact=len(left & right),
                only_tga=sorted(left-right), only_other=sorted(right-left),
                tga_sha256=hashlib.sha256(tga).hexdigest(),
                other_sha256=hashlib.sha256(other).hexdigest(),
                full_label_match=left == right, official_code_verified=False,
                publication_approved=False)

def boundary_profile(raw, tga):
    rows = parse_candidate(tga)
    ref = Counter(label(r["district_name"]) for r in rows)
    obj = read_json(raw)
    if obj.get("type") != "FeatureCollection" or not isinstance(obj.get("features"), list):
        raise ValueError("boundary_shape")
    names, ids, fields = Counter(), set(), Counter()
    for feat in obj["features"]:
        p = feat["properties"]
        if p.get("shapeGroup") != "TUR" or p.get("shapeType") != "ADM2":
            raise ValueError("boundary_scope")
        sid = p["shapeID"]
        if not isinstance(sid, str) or not sid or sid in ids:
            raise ValueError("boundary_id")
        ids.add(sid)
        if feat.get("geometry", {}).get("type") not in ("Polygon", "MultiPolygon"):
            raise ValueError("boundary_geometry_type")
        names[label(p["shapeName"])] += 1
        fields.update(p.keys())
    # Name counts are a diagnostic only, never an assignment of a parent province.
    return dict(features=len(ids), property_fields=dict(sorted(fields.items())),
                label_multiset_overlap=sum((ref & names).values()),
                repeated_boundary_labels=sum(n > 1 for n in names.values()),
                boundary_only_labels=sum((names-ref).values()),
                reference_only_labels=sum((ref-names).values()),
                sha256=hashlib.sha256(raw).hexdigest(),
                parent_verified=False, geometry_verified=False, publication_approved=False)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("tga", type=Path)
    p.add_argument("other", type=Path)
    p.add_argument("boundary", type=Path)
    args = p.parse_args()
    tga = args.tga.read_bytes()
    if hashlib.sha256(tga).hexdigest() != "2279fb7da51f15a87af051a58641e9f4e6f1afd738b59ff182cdba5d76e296de":
        raise ValueError("tga_revision_changed")
    print(json.dumps({"comparison": compare(tga, args.other.read_bytes())}, ensure_ascii=True))
    print(json.dumps({"boundary_profile": boundary_profile(args.boundary.read_bytes(), tga)}, ensure_ascii=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
