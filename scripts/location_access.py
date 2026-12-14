"""Review-only location/access contract. No route request or publication writer.

A display point is not an entrance. Each proposed access point is separately
identified, mode/role scoped and has its own revision-bound field lineage.
The permission evaluator checks declarations, not evidence authenticity.
"""
from scripts.publication_policy import assess, validate_policy, day, url
from scripts.source_ingestion import coordinates, identifier

MODES = ("walking", "driving")
ROLES = {"walking": {"entrance", "exit"}, "driving": {"entrance", "exit", "parking"}}
MAP_FIELDS = {"lat", "lon"}
ACCESS_FIELDS = {"access_lat", "access_lon", "access_mode", "access_role"}
MAX_ACCESS_POINTS = 16


def shape(value, keys, reason):
    if not isinstance(value, dict) or set(value) != keys:
        raise ValueError(reason)


def point_review(point, fields, policy, as_of):
    coords = coordinates(point["lat"], point["lon"])
    if not isinstance(point["lineage"], dict) or set(point["lineage"]) != fields:
        raise ValueError("point_lineage_coverage")
    if not url(point["evidence_url"]):
        raise ValueError("point_evidence_url")
    permissions = assess(policy, point["lineage"], as_of=as_of)
    # No coordinate or URL emitted in the diagnostic result.
    return coords, permissions


def review(record, policy, *, as_of):
    """Validate candidates and return metadata only. Never grants access.

    Missing entrance stays missing, even when a map pin has approved fields.
    A driving exit or parking spot cannot silently become a driving entrance.
    Even an independently cited point with declared permissions still needs
    authenticated evidence, geometry/physical access review and publication.
    """
    validate_policy(policy)
    day(as_of)
    shape(record, {"place_id", "map_point", "access_points"}, "location_record")
    pid = identifier(record["place_id"])
    if pid != record["place_id"]:
        raise ValueError("location_identity")
    map_point = record["map_point"]
    shape(map_point, {"lat", "lon", "lineage", "evidence_url"}, "map_point_shape")
    map_coords, map_permissions = point_review(map_point, MAP_FIELDS, policy, as_of)
    entries = record["access_points"]
    if not isinstance(entries, list) or len(entries) > MAX_ACCESS_POINTS:
        raise ValueError("access_point_limit")
    seen = set()
    result = []
    for point in entries:
        shape(point, {"id", "mode", "role", "lat", "lon", "lineage", "evidence_url"}, "access_point_shape")
        aid = identifier(point["id"])
        if aid != point["id"] or aid in seen or aid == pid:
            raise ValueError("access_identity")
        seen.add(aid)
        mode, role = point["mode"], point["role"]
        if not isinstance(mode, str) or mode not in ROLES or not isinstance(role, str) or role not in ROLES[mode]:
            raise ValueError("access_mode_role")
        access_coords, permissions = point_review(point, ACCESS_FIELDS, policy, as_of)
        # Coincidence may be legitimate, but cannot replace entrance evidence.
        result.append({"id": aid, "mode": mode, "role": role,
                       "coincident_with_map": access_coords == map_coords,
                       "declared_permissions_pass": permissions["declared_permissions_pass"],
                       "denied_fields": permissions["denied_fields"],
                       "provenance_verified": False, "physical_access_verified": False,
                       "navigation_approved": False})
    modes = {}
    for mode in MODES:
        entrances = [p for p in result if p["mode"] == mode and p["role"] == "entrance"]
        modes[mode] = {"status": "review_required" if entrances else "entrance_unknown",
                       "entrance_candidates": len(entrances), "navigation_approved": False}
    return {"place_id": pid, "map_declared_permissions_pass": map_permissions["declared_permissions_pass"],
            "map_denied_fields": map_permissions["denied_fields"], "map_location_verified": False,
            "access_points": result, "modes": modes, "provenance_verified": False,
            "publication_approved": False, "publication_lock": True}
