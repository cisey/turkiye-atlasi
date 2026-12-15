"""Read-only building footprint diagnostics for two museum candidates."""
import json
from pyproj import CRS, Transformer
from shapely.geometry import Point, Polygon
from shapely.ops import transform
from scripts.source_ingestion import coordinates, revision
from scripts.publication_policy import unique
from scripts.museum_review import compare

WAYS={"Q27890315":1157956158,"Q6009286":223406450}
def footprint(raw,qid):
    if not 0<len(raw)<=2*1024*1024:
        raise ValueError("osm_response_size")
    doc=json.loads(raw.decode("utf-8"),object_pairs_hook=unique)
    elements=doc["elements"]
    ways=[e for e in elements if e["type"]=="way"]
    if len(ways)!=1 or ways[0]["id"]!=WAYS[qid]:
        raise ValueError("osm_way_identity")
    way=ways[0]
    tags=way.get("tags",{})
    if tags.get("wikidata")!=qid or tags.get("tourism")!="museum" or not tags.get("building"):
        raise ValueError("osm_way_tags")
    nodes={}
    for e in elements:
        if e["type"]=="node":
            if e["id"] in nodes:
                raise ValueError("osm_duplicate_node")
            lat,lon=coordinates(e["lat"],e["lon"])
            nodes[e["id"]]=(lon,lat)
    ids=way["nodes"]
    if len(ids)<4 or ids[0]!=ids[-1] or any(i not in nodes for i in ids):
        raise ValueError("osm_way_ring")
    geom=Polygon([nodes[i] for i in ids])
    if not geom.is_valid or geom.is_empty or geom.area<=0:
        raise ValueError("osm_geometry")
    return geom,way["version"]

def distance_to_outline(geom,pin):
    if pin is None:
        return None
    lat,lon=coordinates(*pin)
    point=Point(lon,lat)
    local=Transformer.from_crs(4326,CRS.from_proj4(f"+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m"),always_xy=True).transform
    return {"inside_or_boundary":bool(geom.covers(point)),
            "distance_m":round(transform(local,geom).distance(Point(0,0)),1)}

def review(row,raw):
    geom,version=footprint(raw,row["id"])
    return {"way":WAYS[row["id"]],"version":version,"response_revision":revision(raw),
            "wiki":distance_to_outline(geom,[row["lat"],row["lon"]]),
            "reference":distance_to_outline(geom,row["reference_pin"]),
            "entrance_verified":False,"publication_approved":False}
