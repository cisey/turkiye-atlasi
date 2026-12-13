"""Spatial validation against explicitly supplied WGS84 polygons; never a publication grant."""
import math
from shapely import Point, STRtree
from shapely.geometry import shape
from shapely.errors import GEOSException

def number(v, lo, hi):
    return type(v) in (int, float) and lo <= v <= hi and math.isfinite(v)

def polygon(geometry):
    if not isinstance(geometry, dict) or geometry.get("type") not in ("Polygon", "MultiPolygon"):
        raise ValueError("geometry_type")
    polys = [geometry.get("coordinates")] if geometry["type"] == "Polygon" else geometry.get("coordinates")
    if not isinstance(polys, (list, tuple)) or not polys:
        raise ValueError("geometry_coordinates")
    for poly in polys:
        if not isinstance(poly, (list, tuple)) or not poly:
            raise ValueError("geometry_coordinates")
        for ring in poly:
            if not isinstance(ring, (list, tuple)) or len(ring) < 4:
                raise ValueError("geometry_ring")
            for pos in ring:
                if not isinstance(pos, (list, tuple)) or len(pos) != 2 or not number(pos[0], -180, 180) or not number(pos[1], -90, 90):
                    raise ValueError("geometry_position")
            if ring[0] != ring[-1]:
                raise ValueError("geometry_ring_open")
    try:
        geom = shape(geometry)
        if geom.is_empty or not geom.is_valid or geom.area <= 0:
            raise ValueError("geometry_invalid")
    except GEOSException as exc:
        raise ValueError("geometry_invalid") from exc
    return geom

class BoundaryIndex:
    """Input rows have unique id, optional parent_id and GeoJSON geometry."""
    def __init__(self, rows):
        self.ids, self.parents, self.geoms = [], [], []
        seen = set()
        for row in rows:
            sid = row["id"]
            if not isinstance(sid, str) or not sid.strip() or sid in seen:
                raise ValueError("boundary_id")
            parent = row.get("parent_id")
            if parent is not None and (not isinstance(parent, str) or not parent.strip()):
                raise ValueError("parent_id")
            geom = polygon(row["geometry"])
            seen.add(sid)
            self.ids.append(sid)
            self.parents.append(parent)
            self.geoms.append(geom)
        if not self.geoms:
            raise ValueError("empty_index")
        self.tree = STRtree(self.geoms)
        self.by_id = {sid: i for i, sid in enumerate(self.ids)}

    def locate(self, lat, lon):
        if not number(lat, -90, 90) or not number(lon, -180, 180):
            return {"status": "invalid_coordinate", "id": None, "candidates": []}
        point = Point(lon, lat)
        hits = sorted(int(i) for i in self.tree.query(point, predicate="covered_by"))
        ids = sorted(self.ids[i] for i in hits)
        if not hits:
            status = "outside"
        elif len(hits) > 1:
            status = "ambiguous"
        elif not self.geoms[hits[0]].contains(point):
            status = "on_boundary"
        else:
            return {"status": "inside", "id": ids[0], "candidates": ids}
        return {"status": status, "id": None, "candidates": ids}

def validate_location(provinces, districts, lat, lon, province_id, district_id=None):
    """A match means spatial agreement only, not venue identity or data approval."""
    result = {"status": None, "province": None, "district": None, "publication_approved": False}
    p = provinces.locate(lat, lon)
    result["province"] = p
    if p["status"] != "inside":
        result["status"] = "province_" + p["status"]
        return result
    if province_id != p["id"]:
        result["status"] = "province_mismatch"
        return result
    d = districts.locate(lat, lon)
    result["district"] = d
    if d["status"] != "inside":
        result["status"] = "district_" + d["status"]
        return result
    i = districts.by_id[d["id"]]
    if districts.parents[i] != p["id"]:
        result["status"] = "district_parent_unverified"
    elif district_id is None:
        result["status"] = "district_missing"
    elif district_id != d["id"]:
        result["status"] = "district_mismatch"
    else:
        result["status"] = "spatial_match"
    return result
