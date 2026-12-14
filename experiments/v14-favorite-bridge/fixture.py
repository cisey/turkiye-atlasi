"""CI-only isolated HTTP review, never production export."""
from pathlib import Path
import sys
from scripts import favorite_bridge as bridge, scale_preview as v3
from scripts.place_migration import load_registry


def build(root):
    root = Path(root)
    if not root.is_dir() or any(p.is_symlink() for p in (root, *root.parents)):
        raise ValueError("fixture_directory")
    doc, index, payload, rows = bridge.build()
    registry = load_registry()
    states = {e["id"]: registry.get(e["id"]) for e in registry.export()["events"]
              if e["op"] == "create"}
    unresolved = {e["v2"]["id"] for e in doc["entries"] if e["target_id"] is None}
    v3.require(set(rows).isdisjoint(unresolved), "bridge_coverage_overlap")
    v3.require(set(rows) | unresolved == set(states), "bridge_coverage_missing")
    v3.require(all(s["status"] == "active" for s in states.values()), "bridge_coverage_state")
    # Explicit coverage catalog: not a V14 lifecycle root, no ledger or aliases.
    doc["coverage"] = dict(active_projected=sorted(rows),
                           active_unresolved=sorted(unresolved))
    raw = v3.encode(doc)
    (root/"bridge.json").write_bytes(raw)
    (root/"trusted-fixture.js").write_bytes(
        b"globalThis.BRIDGE_PINS=Object.freeze(" +
        v3.encode(dict(mappingHash=v3.digest(raw), targetRelease=index["release"])).rstrip() +
        b");\n")
    data = root/"scale-preview-data"
    data.mkdir()
    (data/"index.json").write_bytes(v3.encode(index))
    for path, part in payload.items():
        dest = data/"releases"/index["release"]/path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(part)


if __name__ == "__main__":
    build(sys.argv[1])
