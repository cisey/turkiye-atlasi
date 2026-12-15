"""Read-only pilot audit of pinned Topografya TopoJSON boundaries."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from shapely import STRtree, union_all
from scripts.geo_validation import polygon, number
from scripts.audit_district_reference import parse_candidate, unique_object
from scripts.district_index import label
from scripts.audit_boundary_overlap import project

CODES=("41","54")
BLOBS={"41":"5846297376d5d313b8ce6885d371e0b9ced4f040",
       "54":"da534f37b728bda955dff1f9cf6f052ce0df3ccc",
       "il":"b86fe059df7d6b62b7bb6cd62a990e17aa3d7326"}
def blob(raw):
    return hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()

def decode(raw, key, codes=None):
    doc=json.loads(raw.decode("utf-8"),object_pairs_hook=unique_object)
    if doc.get("type")!="Topology":
        raise ValueError("topology_type")
    scale=doc["transform"]["scale"]
    offset=doc["transform"]["translate"]
    if len(scale)!=2 or len(offset)!=2 or not all(number(v,0,1) and v>0 for v in scale):
        raise ValueError("transform_scale")
    if not number(offset[0],-180,180) or not number(offset[1],-90,90):
        raise ValueError("transform_offset")
    arcs=[]
    for arc in doc["arcs"]:
        x=y=0
        points=[]
        for dx,dy in arc:
            if type(dx) is not int or type(dy) is not int:
                raise ValueError("arc_delta")
            x+=dx
            y+=dy
            points.append([x*scale[0]+offset[0],y*scale[1]+offset[1]])
        if len(points)<2:
            raise ValueError("arc_length")
        arcs.append(points)
    def ring(refs):
        out=[]
        for ref in refs:
            if type(ref) is not int or not 0 <= (ref if ref>=0 else ~ref)<len(arcs):
                raise ValueError("arc_ref")
            points=arcs[ref] if ref>=0 else arcs[~ref][::-1]
            if out and out[-1]!=points[0]:
                raise ValueError("arc_join")
            out.extend(points if not out else points[1:])
        return out
    collection=doc["objects"][key]
    if collection["type"]!="GeometryCollection":
        raise ValueError("collection")
    rows=[]
    for g in collection["geometries"]:
        if codes is not None and g["properties"]["il_kodu"] not in codes:
            continue
        if g["type"]=="Polygon":
            coords=[ring(r) for r in g["arcs"]]
        elif g["type"]=="MultiPolygon":
            coords=[[ring(r) for r in p] for p in g["arcs"]]
        else:
            raise ValueError("polygon_type")
        try:
            geom=polygon({"type":g["type"],"coordinates":coords})
        except ValueError as exc:
            raise ValueError(f"invalid_shape:{key}:{g['properties'].get('osm_id')}:{exc}") from exc
        rows.append((g["properties"],geom))
    return rows

def audit(province, districts, reference, code):
    ref={label(r["district_name"]) for r in reference if r["province_code"]==code}
    names=Counter()
    ids=set()
    shapes=[]
    for p,g in districts:
        if p["il_kodu"]!=code or label(p["il_adi"])!=label(province[0]["il_adi"]):
            raise ValueError("parent_label")
        sid=p["osm_id"]
        if type(sid) is not int or sid<=0 or sid in ids:
            raise ValueError("osm_id")
        ids.add(sid)
        names[label(p["ilce_adi"])]+=1
        shapes.append(project(g))
    parent=project(province[1])
    union=union_all(shapes)
    tree=STRtree(shapes)
    overlap_pairs=0
    overlap_area=0.
    for i,g in enumerate(shapes):
        for j in tree.query(g,predicate="intersects"):
            if int(j)<=i:
                continue
            a=g.intersection(shapes[int(j)]).area
            if a>0:
                overlap_pairs+=1
                overlap_area+=a
    return {"reference_count":len(ref),"district_count":len(districts),
            "exact_names":len(ref & names.keys()),"missing":sorted(ref-names.keys()),
            "extra":sorted(names.keys()-ref),"duplicate_names":sum(v-1 for v in names.values()),
            "overlap_pairs":overlap_pairs,"pair_overlap_km2":round(overlap_area/1e6,6),
            "province_uncovered_pct":round(parent.difference(union).area/parent.area*100,6),
            "district_outside_pct":round(union.difference(parent).area/union.area*100,6),
            "publication_approved":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("tga","il","kocaeli","sakarya"):
        p.add_argument(key,type=Path)
    a=p.parse_args()
    tga=a.tga.read_bytes()
    if hashlib.sha256(tga).hexdigest()!="2279fb7da51f15a87af051a58641e9f4e6f1afd738b59ff182cdba5d76e296de":
        raise ValueError("tga_revision_changed")
    ref=parse_candidate(tga)
    raw={k:v.read_bytes() for k,v in (("il",a.il),("41",a.kocaeli),("54",a.sakarya))}
    for k,v in raw.items():
        if blob(v)!=BLOBS[k]:
            raise ValueError("boundary_revision_changed:"+k)
    provinces=decode(raw["il"],"il",CODES)
    if sorted(p["il_kodu"] for p,g in provinces)!=list(CODES):
        raise ValueError("province_scope")
    out={p["il_kodu"]:audit((p,g),decode(raw[p["il_kodu"]],"ilce"),ref,p["il_kodu"]) for p,g in provinces}
    print(json.dumps({"topografya":"v2026.10.0","pilot":out,"publication_approved":False},ensure_ascii=False,sort_keys=True))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
