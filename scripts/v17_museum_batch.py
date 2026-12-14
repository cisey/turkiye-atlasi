"""V17 bounded CC0 museum discovery and unpublished candidate review.

No production writer, no artifacts, no coordinates or names in CI output.
Run one discovery request and one bounded entity snapshot; old 18 hints
remain even if discovery returns no extra QIDs. A source candidate is not a
verified institution, pin or entrance.
"""
import argparse
from collections import Counter
import hashlib
import html
import json
import math
import re
from pathlib import Path
import urllib.parse
import urllib.request

from scripts.publication_policy import unique
from scripts.source_ingestion import clean, coordinates, reject_constant
from scripts.v16_pilot_bundle import values
from scripts.v16_normalization import RESERVED

HINTS = {
    "41": ("Q5237722","Q6009286","Q106114079","Q27890315","Q28197519",
           "Q106624186","Q106858914","Q108802041","Q101265669","Q104669707",
           "Q132681939","Q118955894","Q132681828","Q132681829","Q132681998"),
    "54": ("Q6047922","Q28136525","Q20476230"),
}
LIMIT = 30
MAX_BYTES = 8 * 1024 * 1024
QID = re.compile(r"Q[1-9][0-9]*")
LICENSE = "https://www.wikidata.org/wiki/Wikidata:Licensing"
PROVINCES = {"Q83965": "41", "Q83069": "54"}
QUERY = """SELECT DISTINCT ?item ?province WHERE {
 VALUES ?province { wd:Q83965 wd:Q83069 }
 { ?item wdt:P131 ?province }
 UNION { ?item wdt:P131/wdt:P131 ?province }
 ?item wdt:P31/wdt:P279* wd:Q33506 .
} ORDER BY ?item ?province LIMIT 60"""


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(doc):
    return json.dumps(doc, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()


def decode(raw):
    if not isinstance(raw, bytes) or not 0 < len(raw) <= MAX_BYTES:
        raise ValueError("snapshot_size")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=reject_constant)


def fetch(url, params):
    request = urllib.request.Request(url + "?" + urllib.parse.urlencode(params),
        headers={"User-Agent": "TurkiyeAtlasiPilot/0.1 (https://github.com/cisey/turkiye-atlasi)", "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=30) as response:
        raw = response.read(MAX_BYTES + 1)
    if not 0 < len(raw) <= MAX_BYTES:
        raise ValueError("response_size")
    return raw


def select(discovery=None):
    selected = {qid: {code} for code, ids in HINTS.items() for qid in ids}
    if discovery is not None:
        extra = {code: set() for code in HINTS}
        for row in decode(discovery)["results"]["bindings"]:
            item = row["item"]["value"].rsplit("/", 1)[-1]
            province = row["province"]["value"].rsplit("/", 1)[-1]
            if not QID.fullmatch(item) or province not in PROVINCES:
                raise ValueError("discovery_shape")
            code = PROVINCES[province]
            if item in selected:
                selected[item].add(code)
            else:
                extra[code].add(item)
        # Alternate provinces when adding new candidates; retain duplicate
        # province hints as a conflict, not as two separate places.
        for i in range(max(map(len, extra.values()), default=0)):
            for code in sorted(extra):
                ids = sorted(extra[code], key=lambda q: int(q[1:]))
                if i < len(ids):
                    q = ids[i]
                    if q in selected:
                        selected[q].add(code)
                    elif len(selected) < LIMIT:
                        selected[q] = {code}
    return selected


def candidate(qid, entity, provinces):
    if not isinstance(entity, dict) or entity.get("id") != qid or entity.get("type") != "item" or "missing" in entity:
        raise ValueError("missing_or_redirect")
    rev = entity.get("lastrevid")
    if type(rev) is not int or rev <= 0:
        raise ValueError("revision_missing")
    name = clean(entity.get("labels", {}).get("tr", {}).get("value"))
    if entity["labels"]["tr"].get("language") != "tr":
        raise ValueError("label_language")
    types = {v["id"] for v in values(entity, "P31")}
    if not types or not all(QID.fullmatch(t) for t in types):
        raise ValueError("class_missing")
    districts = {v["id"] for v in values(entity, "P131")}
    if not all(QID.fullmatch(d) for d in districts):
        raise ValueError("district_claim")
    if len(provinces) != 1:
        raise ValueError("province_hint_conflict")
    if "Q33506" not in types:
        raise ValueError("category_review_required")
    # Missing coordinates do not disqualify an address-only review card.
    points = set()
    for v in values(entity, "P625"):
        if v.get("globe") not in ("http://www.wikidata.org/entity/Q2", "https://www.wikidata.org/entity/Q2"):
            raise ValueError("coordinate_globe")
        points.add(coordinates(v.get("latitude"), v.get("longitude")))
    if len(points) > 1:
        raise ValueError("coordinate_conflict")
    point = next(iter(points)) if points else None
    if point and not (35 <= point[0] <= 43 and 25 <= point[1] <= 46):
        raise ValueError("coordinate_outside_broad_bounds")
    # This broad box is a reject-only filter, never an administrative match.
    return {"id": RESERVED.get(qid, "wikidata:" + qid), "source_id": qid, "name": name,
            "source_revision": rev, "province_hint": next(iter(provinces)),
            "district_claims": sorted(districts), "category": "museum",
            "map_point_candidate": point, "source_url": "https://www.wikidata.org/wiki/" + qid,
            "institution_verified": False, "map_location_verified": False,
            "navigation_approved": False, "publication_approved": False}


def review(selected, raw):
    doc = decode(raw)
    entities = doc.get("entities")
    if "error" in doc or not isinstance(entities, dict) or set(entities) - set(selected):
        raise ValueError("entity_response_scope")
    cards, audit = [], []
    for qid, hints in selected.items():
        entity = entities.get(qid)
        meta = {"qid": qid, "province_hints": sorted(hints)}
        if isinstance(entity, dict):
            meta["entity_sha256"] = digest(encode(entity))
            rev = entity.get("lastrevid")
            if type(rev) is int and rev > 0:
                meta["revision"] = rev
        try:
            card = candidate(qid, entity, hints)
            cards.append(card)
            meta["status"] = "review_candidate"
            meta["has_coordinate_candidate"] = card["map_point_candidate"] is not None
        except (ValueError, TypeError, KeyError, AttributeError) as exc:
            # Only fixed internal reasons; no remote names/error payloads.
            meta["status"] = "quarantine"
            meta["reason"] = str(exc) if isinstance(exc, ValueError) and str(exc) in {
                "missing_or_redirect","revision_missing","label_language","class_missing",
                "district_claim","province_hint_conflict","category_review_required",
                "coordinate_globe","coordinate_conflict","coordinate_outside_broad_bounds"} else "malformed_or_missing_field"
        audit.append(meta)
    counts = Counter(a["status"] for a in audit)
    if len(selected) != len(cards) + counts["quarantine"]:
        raise ValueError("batch_accounting")
    return {"format": "atlas-v17-unpublished-review-v1", "source": "wikidata",
            "license": "CC0-1.0", "license_reference": LICENSE,
            "source_snapshot_sha256": digest(raw), "requested": len(selected),
            "review_candidates": len(cards), "quarantine": counts["quarantine"],
            "excluded": 0, "published_records": 0, "institution_verified": 0,
            "map_location_verified": 0, "navigation_approved": 0,
            "publication_approved": False, "audit": audit}, cards


def pinned_selection(manifest_raw):
    manifest = decode(manifest_raw)
    audit = manifest["audit"]
    selected, pins = {}, {}
    if not isinstance(audit, list) or not 0 < len(audit) <= LIMIT:
        raise ValueError("manifest_scope")
    for entry in audit:
        q = entry["qid"]
        hints = set(entry["province_hints"])
        if not QID.fullmatch(q) or q in selected or not hints or not hints <= set(HINTS):
            raise ValueError("manifest_identity")
        rev, sha = entry["revision"], entry["entity_sha256"]
        if type(rev) is not int or rev <= 0 or not re.fullmatch(r"[0-9a-f]{64}", sha):
            raise ValueError("manifest_pin")
        selected[q], pins[q] = hints, (rev, sha)
    if len(selected) != manifest["requested"]:
        raise ValueError("manifest_count")
    return selected, pins


def verify_pins(raw, pins):
    entities = decode(raw)["entities"]
    if set(entities) != set(pins):
        raise ValueError("manifest_entity_set")
    for q, (rev, sha) in pins.items():
        entity = entities[q]
        if entity.get("lastrevid") != rev or digest(encode(entity)) != sha:
            raise ValueError("manifest_revision_or_hash_mismatch")


def spatial_diagnostics(selected, raw, spatial):
    """Diagnostic for every pinned entity, including category quarantine.
    Polygon agreement does not prove a visitor location or access point.
    District geometry is not a source P131 crosswalk.
    """
    from scripts.geo_validation import validate_location
    entities = decode(raw)["entities"]
    out = {}
    for qid, hints in selected.items():
        entity = entities[qid]
        try:
            classes = sorted({v["id"] for v in values(entity, "P31")})
            districts = sorted({v["id"] for v in values(entity, "P131")})
            pts = set()
            precisions = []
            for v in values(entity, "P625"):
                if v.get("globe") not in ("http://www.wikidata.org/entity/Q2", "https://www.wikidata.org/entity/Q2"):
                    raise ValueError("coordinate_globe")
                pts.add(coordinates(v.get("latitude"), v.get("longitude")))
                p = v.get("precision")
                if type(p) in (int, float) and math.isfinite(p) and 0 < p <= 180:
                    precisions.append(p)
                else:
                    precisions.append(None)
            result = {"p31": classes, "p131": districts, "precision_degrees": precisions,
                      "source_district_claim_verified": False,
                      "map_location_verified": False, "publication_approved": False}
            if len(hints) != 1:
                result["status"] = "province_hint_conflict"
            elif len(pts) == 0:
                result["status"] = "coordinate_missing"
            elif len(pts) != 1:
                result["status"] = "coordinate_conflict"
            else:
                lat, lon = next(iter(pts))
                code = next(iter(hints))
                location = validate_location(spatial.provinces, spatial.districts, lat, lon, code, review_distance_m=80)
                result["status"] = "province_and_district_geometry_match" if location["status"] == "district_missing" else location["status"]
            out[qid] = result
        except (ValueError, TypeError, KeyError, AttributeError):
            out[qid] = {"status": "malformed_spatial_claim", "map_location_verified": False, "publication_approved": False}
    return out


def local_export(directory, raw, summary, cards):
    """Explicit local-only output. Refuse repo paths and existing directories."""
    target = directory.resolve()
    repo = Path(__file__).resolve().parents[1]
    if target == repo or repo in target.parents:
        raise ValueError("review_directory_must_be_outside_repo")
    entities = decode(raw)["entities"]
    by_id = {c["source_id"]: c for c in cards}
    rows = []
    for a in summary["audit"]:
        q = a["qid"]
        c = by_id.get(q)
        label = entities.get(q, {}).get("labels", {}).get("tr", {}).get("value", q)
        rows.append({"qid": q, "name": label if isinstance(label, str) else q,
                     "province_hints": a["province_hints"], "status": a["status"],
                     "reason": a.get("reason"), "point_candidate": c["map_point_candidate"] if c else None,
                     "district_claims": c["district_claims"] if c else [],
                     "revision": a.get("revision"), "entity_sha256": a.get("entity_sha256"),
                     "source_url": "https://www.wikidata.org/wiki/" + q,
                     "spatial": a.get("spatial"),
                     "institution_verified": False, "map_location_verified": False,
                     "navigation_approved": False, "publication_approved": False})
    doc = {"format":"atlas-local-review-v1","publication_approved":False,
           "snapshot_sha256":digest(raw),"license":"CC0-1.0","rows":rows}
    body = []
    for r in rows:
        esc = html.escape
        point = r["point_candidate"]
        link = ""
        if point:
            lat, lon = point
            url = f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=18/{lat}/{lon}"
            link = '<a rel="noopener noreferrer" target="_blank" href="'+esc(url,quote=True)+'">Aday noktayı incele (doğrulanmadı)</a>'
        body.append("<tr><td>"+esc(r["name"])+"</td><td>"+esc(", ".join(r["province_hints"]))+
                    "</td><td>"+esc(r["status"]+" "+(r["reason"] or "")+" / "+((r["spatial"] or {}).get("status","sınır incelemesi yok")))+"</td><td>"+
                    esc(str(point) if point else "—")+"</td><td><a rel=\"noopener noreferrer\" target=\"_blank\" href=\""+
                    esc(r["source_url"],quote=True)+"\">"+esc(r["qid"])+"</a> "+link+"</td></tr>")
    page = """<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Türkiye Atlası — Yerel inceleme</title><style>body{font:16px system-ui;margin:16px;line-height:1.5}main{overflow:auto}table{border-collapse:collapse;width:100%}th,td{padding:9px;text-align:left;border-bottom:1px solid #aaa}a{display:inline-block;margin:4px}caption{text-align:left}</style>
<h1>Gerçek aday incelemesi</h1><p>Yayın dışı. Hiçbir kurum, pin veya giriş doğrulanmış sayılmaz. Kaynak Wikidata CC0; OpenStreetMap bağlantıları yalnız aday konum incelemesi içindir, yol tarifi değildir.</p><main><table><caption>"""+str(len(rows))+""" aday</caption><thead><tr><th>Mekân</th><th>İl ipucu</th><th>Durum</th><th>Aday koordinat</th><th>Kaynak / inceleme</th></tr></thead><tbody>"""+ "".join(body)+"""</tbody></table></main></html>"""
    target.mkdir(mode=0o700, exist_ok=False)
    (target/"snapshot.json").write_bytes(raw)
    (target/"review.json").write_bytes(encode(doc))
    (target/"review.html").write_text(page,encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--discovery", type=Path, help="Optional local raw discovery response")
    parser.add_argument("--snapshot", type=Path, help="Optional local raw entity snapshot")
    parser.add_argument("--pinned-batch", type=Path, help="Previously recorded batch manifest")
    parser.add_argument("--review-dir", type=Path, help="New local directory outside repository; never an artifact")
    parser.add_argument("--boundaries", nargs=4, type=Path, metavar=("TGA", "IL", "KOCAELI", "SAKARYA"), help="Pinned local boundary diagnostics")
    args = parser.parse_args()
    discovery = None
    pins = None
    discovery_status = "ok"
    if args.pinned_batch:
        if args.discovery:
            parser.error("--pinned-batch and --discovery cannot be combined")
        selected, pins = pinned_selection(args.pinned_batch.read_bytes())
        discovery_status = "pinned_manifest"
    else:
        try:
            discovery = args.discovery.read_bytes() if args.discovery else fetch("https://query.wikidata.org/sparql", {"query": QUERY, "format": "json"})
            selected = select(discovery)
        except (OSError, ValueError, TypeError, KeyError, AttributeError):
            if args.discovery:
                raise
            discovery_status = "unavailable"
            selected = select()
    raw = args.snapshot.read_bytes() if args.snapshot else fetch("https://www.wikidata.org/w/api.php", {
        "action": "wbgetentities", "ids": "|".join(selected), "props": "info|labels|claims",
        "languages": "tr", "format": "json", "formatversion": "2"})
    if pins is not None:
        verify_pins(raw, pins)
    summary, cards = review(selected, raw)
    summary["discovery_status"] = discovery_status
    summary["discovery_sha256"] = digest(discovery) if discovery_status == "ok" else None
    if args.boundaries:
        from scripts.topografya_review import TopografyaReview
        spatial = TopografyaReview(*args.boundaries)
        results = spatial_diagnostics(selected, raw, spatial)
        for entry in summary["audit"]:
            entry["spatial"] = results[entry["qid"]]
        summary["spatial_counts"] = dict(Counter(v["status"] for v in results.values()))
        summary["boundary_revisions"] = spatial.revisions
        summary["reference_revision"] = spatial.reference_revision
    if args.review_dir:
        local_export(args.review_dir, raw, summary, cards)
        summary["local_review_rows"] = len(decode((args.review_dir/"review.json").read_bytes())["rows"])
    # CI still emits only metadata; explicit local export is separate.
    print("V17 BATCH " + json.dumps(summary, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
