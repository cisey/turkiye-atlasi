"""Offline V13 -> V14 favorite bridge for the pinned synthetic fixture ONLY.

This is not a browser migration or lifecycle release. No writes, no real input
and no name/coordinate matching. The target is reconstructed from the original
pinned registry, never from the independent sequential scale generator.
"""
from scripts import scale_preview as v3
from scripts.identity_preview import assemble_identity_preview
from scripts.place_migration import (
    LEGACY_RELEASE, LEDGER_BLOB, SNAPSHOT_FIELDS, rehearse,
)

# Explicit fixture-only district translation; missing districts are not guessed.
DISTRICTS = {
    ("41", "demo-41-izmit", "İzmit"): "demo-41-1",
    ("54", "demo-54-adapazari", "Adapazarı"): "demo-54-1",
}
FIELDS = set(SNAPSHOT_FIELDS) | {"release"}
FORMAT = "atlas-synthetic-favorite-bridge-v1"


def snapshot(row, release):
    return dict({k: row[k] for k in SNAPSHOT_FIELDS}, release=release)


def build():
    """Reconstruct a small dedicated target and exact old snapshot bindings.

    V3 requires a district; records without a proven translation stay in the
    original universe. This partial projection is not a complete registry
    lifecycle view and must not be used as one.
    """
    prior, pairs = rehearse()
    v2_index, _ = assemble_identity_preview()
    rows = {}
    entries = []
    for old, row in sorted(pairs.items()):
        district = DISTRICTS.get((row["province_code"], row["district_id"],
                                  row["district_name"]))
        target = None
        if district is not None:
            target = dict({k: row[k] for k in
                           ("id", "name", "type", "province_code", "lat", "lon")},
                          district_id=district, synthetic=True,
                          publication_approved=False)
            v3.valid_record(target)
            v3.require(target["id"] not in rows, "bridge_duplicate")
            rows[target["id"]] = target
        entries.append(dict(v1=snapshot(prior[old], LEGACY_RELEASE),
                            v2=snapshot(row, v2_index["release"]),
                            target_id=target["id"] if target else None,
                            old_lat=row["lat"], old_lon=row["lon"]))
    index, payload = v3.assemble(rows.values())
    v3.verify(index, payload)
    doc = dict(format=FORMAT, synthetic=True, publication_approved=False,
               ledger_blob=LEDGER_BLOB, v1_release=LEGACY_RELEASE,
               v2_release=v2_index["release"], target_release=index["release"],
               entries=entries)
    return doc, index, payload, rows


def plan(items, *, source_version, target_index, target_payload):
    """Return review proposals only, against independently reconstructed bytes.

    Entire source batch must be well formed and free of duplicates. Unknown or
    stale snapshots remain in the old list. No storage writes are permitted.
    A caller cannot self-attest a foreign target by recomputing its hashes.
    """
    doc, index, payload, rows = build()
    v3.require(target_index == index and target_payload == payload,
               "bridge_target_mismatch")
    v3.require(type(source_version) is int and source_version in (1, 2),
               "bridge_source_version")
    v3.require(isinstance(items, list) and len(items) <= 500, "bridge_batch")
    key = "v1" if source_version == 1 else "v2"
    entries = {e[key]["id"]: e for e in doc["entries"]}
    ids = set()
    for item in items:
        v3.require(isinstance(item, dict) and set(item) == FIELDS and
                   isinstance(item["id"], str) and item["id"] not in ids,
                   "bridge_source_shape_or_duplicate")
        ids.add(item["id"])
    result = []
    for item in items:
        entry = entries.get(item["id"])
        if entry is None or item != entry[key]:
            result.append(dict(status="retain", id=item["id"],
                               reason="unknown_or_stale_snapshot"))
        elif entry["target_id"] is None:
            result.append(dict(status="retain", id=item["id"],
                               reason="district_unresolved"))
        else:
            row = rows[entry["target_id"]]
            target = {k: row[k] for k in ("id", "name", "type", "province_code",
                                         "district_id", "lat", "lon")}
            target["release"] = index["release"]
            result.append(dict(status="review_required", id=item["id"],
                               target=target, old_lat=entry["old_lat"],
                               old_lon=entry["old_lon"]))
    return dict(source_release=doc[key+"_release"],
                target_release=index["release"], proposals=result,
                publication_approved=False)
