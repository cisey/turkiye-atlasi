"""Two-record V16 local review bundle. Never writes a public package."""
import hashlib
import json
from pathlib import Path
from scripts.publication_policy import load_policy, assess, unique
from scripts.source_ingestion import clean, coordinates, revision, reject_constant
from scripts.location_access import review

TARGETS = {
    "Q28197519": (2578165491, "Q129649", "41", "İzmit"),
    "Q6047922": (2578164945, "Q1966518", "54", "Adapazarı"),
}
MAX_BYTES = 2 * 1024 * 1024
ADAPTER_REV = revision(Path(__file__).read_bytes())


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def values(entity, prop):
    claims = entity.get("claims", {}).get(prop, [])
    if not isinstance(claims, list) or any(not isinstance(c, dict) or c.get("rank") not in ("preferred", "normal", "deprecated") for c in claims):
        raise ValueError("claim_shape")
    preferred = [c for c in claims if c["rank"] == "preferred"]
    selected = preferred or [c for c in claims if c["rank"] == "normal"]
    result = []
    for c in selected:
        snak = c.get("mainsnak", {})
        if snak.get("snaktype") != "value" or snak.get("property") != prop:
            raise ValueError("claim_value")
        result.append(snak["datavalue"]["value"])
    return result


def convert(qid, raw, policy, *, as_of):
    if qid not in TARGETS or not isinstance(raw, bytes) or not 0 < len(raw) <= MAX_BYTES:
        raise ValueError("pilot_scope")
    rev, district, province, district_name = TARGETS[qid]
    file_id = qid.lower()
    pin = policy["sources"]["wikidata"]["files"][file_id]
    url = f"https://www.wikidata.org/wiki/Special:EntityData/{qid}.json?revision={rev}"
    if pin["reference"] != url or pin["revision"] != revision(raw):
        raise ValueError("pilot_pin_mismatch")
    doc = json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=reject_constant)
    if not isinstance(doc, dict) or "error" in doc or not isinstance(doc.get("entities"), dict) or set(doc["entities"]) != {qid}:
        raise ValueError("pilot_entity_set")
    entity = doc["entities"][qid]
    if entity.get("id") != qid or entity.get("type") != "item" or entity.get("lastrevid") != rev or "missing" in entity:
        raise ValueError("pilot_entity_revision")
    label = entity.get("labels", {}).get("tr", {})
    if label.get("language") != "tr":
        raise ValueError("pilot_label")
    name = clean(label.get("value"))
    if {v["id"] for v in values(entity, "P31")} != {"Q33506"} or {v["id"] for v in values(entity, "P131")} != {district}:
        raise ValueError("pilot_class_or_district")
    points = set()
    for v in values(entity, "P625"):
        if v.get("globe") not in ("http://www.wikidata.org/entity/Q2", "https://www.wikidata.org/entity/Q2"):
            raise ValueError("pilot_globe")
        points.add(coordinates(v.get("latitude"), v.get("longitude")))
    if len(points) != 1:
        raise ValueError("pilot_coordinate")
    lat, lon = next(iter(points))
    def raw_dep(field):
        return {"source": "wikidata", "file": file_id, "revision": pin["revision"], "field": "raw.wikidata." + field}
    # The mapping rules are not approved yet. Keep their dependency explicit
    # rather than transferring the source's CC0 permission to derived fields.
    rule = {"source": "atlas_v16_adapter", "revision": ADAPTER_REV, "field": "rule.adapter"}
    record = {"id": "wikidata:" + qid, "source": "wikidata", "source_id": qid,
              "name": name, "lat": lat, "lon": lon, "type": "gezi", "category": "müze",
              "province_code": province, "district_name": district_name}
    lineage = {"id": [raw_dep("qid"), rule], "source": [raw_dep("qid"), rule],
               "source_id": [raw_dep("qid")], "name": [raw_dep("label_tr")],
               "lat": [raw_dep("p625")], "lon": [raw_dep("p625")],
               "type": [raw_dep("p31"), rule], "category": [raw_dep("p31"), rule],
               "province_code": [raw_dep("p131"), rule], "district_name": [raw_dep("p131"), rule]}
    if set(record) != set(lineage):
        raise ValueError("pilot_lineage")
    permission = assess(policy, lineage, as_of=as_of)
    access = review({"place_id": record["id"], "map_point": {"lat": lat, "lon": lon,
                    "lineage": {k: lineage[k] for k in ("lat", "lon")}, "evidence_url": url},
                    "access_points": []}, policy, as_of=as_of)
    return {"record": record, "lineage": lineage, "permission": permission,
            "source_revision": pin["revision"], "entity_revision": rev, "source_reference": url,
            "district_source_id": district, "access": access,
            "identity_review_required": True, "publication_approved": False}


def build(raw_by_qid, policy_raw, *, as_of):
    if set(raw_by_qid) != set(TARGETS):
        raise ValueError("pilot_scope")
    policy = load_policy(policy_raw)
    if set(policy["sources"]) != {"wikidata"} or set(policy["sources"]["wikidata"]["files"]) != {q.lower() for q in TARGETS}:
        raise ValueError("pilot_policy_scope")
    candidates = [convert(q, raw_by_qid[q], policy, as_of=as_of) for q in sorted(TARGETS)]
    if len({c["record"]["id"] for c in candidates}) != len(candidates):
        raise ValueError("pilot_duplicate")
    return {"format": "atlas-v16-private-review-v1", "reviewed_on": as_of,
            "adapter_revision": ADAPTER_REV, "policy_revision": revision(policy_raw),
            "candidates": candidates, "publication_approved": False, "published_records": 0}


def report(bundle):
    # Never serialize raw names, coordinates or review bundle into public logs.
    return {"format": bundle["format"], "bundle_sha256": hashlib.sha256(encode(bundle)).hexdigest(),
            "candidate_count": len(bundle["candidates"]), "published_records": 0,
            "publication_approved": False,
            "candidates": [{"source_id": c["record"]["source_id"], "record_fields": sorted(c["record"]),
                            "lineage_fields": sorted(c["lineage"]), "denied_fields": c["permission"]["denied_fields"],
                            "map_declared_permissions_pass": c["access"]["map_declared_permissions_pass"],
                            "map_location_verified": False, "navigation_approved": False,
                            "publication_approved": False} for c in bundle["candidates"]]}
