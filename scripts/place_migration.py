"""V13B isolated migration rehearsal; never writes active packages or bookmarks."""
import hashlib
import json
from collections import Counter
from scripts.place_registry import PlaceRegistry
from scripts.preview_package import ROOT, collect, preview_records, sha, assemble
from scripts.publication_policy import unique

LEDGER = ROOT / "tests/fixtures/place-registry-v1.json"
LEDGER_BLOB = "eb3a74f80df9786be355d0eb7f5428be193f50a8"
LEGACY_RELEASE = "d616a9badab8857c09d555dfbe273c6de5e8e2d7eb684c6c1adaf7d4e771d61e"
SNAPSHOT_FIELDS = ("id", "type", "province_code", "name", "district_name")


def load_registry():
    raw = LEDGER.read_bytes()
    actual = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    if actual != LEDGER_BLOB:
        raise ValueError("ledger_blob_mismatch")
    return PlaceRegistry(json.loads(raw.decode("utf-8"), object_pairs_hook=unique))


def candidate(results, registry):
    """Map only existing accepted synthetic rows; never infer a match from metadata."""
    prior = {r["id"]: r for r in preview_records(results)}
    identities = Counter(k for result in results for k in result["identity_keys"] if k is not None)
    pairs = {}
    for result in results:
        for item in result["review_candidates"]:
            r = item["record"]
            if identities[r["id"]] != 1:
                continue
            old = "synthetic:" + r["type"] + ":" + sha(r["id"].encode())[:24]
            if old not in prior:
                raise ValueError("legacy_row_missing")
            resolved = registry.lookup("demo-" + r["source"], "demo-" + r["source_id"])
            if resolved is None or resolved["status"] != "active":
                raise ValueError("registry_identity_unresolved")
            if resolved["kind"] != r["type"]:
                raise ValueError("registry_kind_conflict")
            if old in pairs:
                raise ValueError("legacy_collision")
            pairs[old] = dict(prior[old], id=resolved["id"])
    if set(pairs) != set(prior):
        raise ValueError("migration_coverage")
    if len({r["id"] for r in pairs.values()}) != len(pairs):
        raise ValueError("registry_collision")
    return prior, pairs


def rehearse():
    registry = load_registry()
    results, _ = collect()
    prior, pairs = candidate(results, registry)
    manifest, _ = assemble()
    if manifest["release"] != LEGACY_RELEASE or len(prior) != 6:
        raise ValueError("legacy_baseline_changed")
    return prior, pairs


def plan_bookmark(item, prior, pairs):
    """Only exact, known-release snapshots qualify; caller retains original.

    Returned candidate is not yet a bookmark: its future release must be bound
    and verified by the client before any write. Unknown/stale snapshots are
    explicitly retained for review, not dropped or guessed.
    """
    if not isinstance(item, dict) or set(item) != set(SNAPSHOT_FIELDS) | {"release"}:
        return {"status": "review_required", "reason": "bookmark_shape"}
    old = item["id"]
    if not isinstance(old, str) or item["release"] != LEGACY_RELEASE or old not in prior:
        return {"status": "review_required", "reason": "unknown_legacy_snapshot"}
    if any(item[k] != prior[old][k] for k in SNAPSHOT_FIELDS):
        return {"status": "review_required", "reason": "legacy_snapshot_mismatch"}
    row = pairs.get(old)
    if row is None:
        return {"status": "review_required", "reason": "identity_unresolved"}
    return {"status": "candidate", "legacy_id": old,
            "snapshot": {k: row[k] for k in SNAPSHOT_FIELDS}}
