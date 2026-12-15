"""Build a small verified lifecycle + V3 fixture for isolated tests."""
import sys
from pathlib import Path
from scripts import scale_preview as v3
from scripts.place_registry import PlaceRegistry
from lifecycle_contract import assemble, verify

def main(root):
    root = Path(root)
    if not root.is_dir() or any(p.is_symlink() for p in (root, *root.parents)):
        raise ValueError("fixture_directory")
    rows = list(v3.generate(8))
    ids = [r["id"] for r in rows]
    registry = PlaceRegistry()
    for row in rows:
        registry.apply(dict(op="create", id=row["id"], kind=row["type"], evidence="demo-create"))
    for source, target in ((0, 1), (1, 2), (3, 4)):
        registry.apply(dict(op="redirect", id=ids[source], target=ids[target], evidence="demo-review"))
    for i in (4, 5):
        registry.apply(dict(op="tombstone", id=ids[i], evidence="demo-retire"))
    index, payload = v3.assemble(rows[i] for i in (2, 6, 7))
    ledger = registry.export()
    sidecar, parts = assemble(ledger, index, payload)
    verify(sidecar, parts, ledger, index, payload)
    for name, manifest, files in (("scale-preview-data", index, payload), ("lifecycle-preview-data", sidecar, parts)):
        base = root / name
        base.mkdir()
        for path, raw in files.items():
            target = base / "releases" / manifest["release"] / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        (base / "index.json").write_bytes(v3.encode(manifest))
    print(v3.encode(dict(expectedRelease=sidecar["release"], expectedDataRelease=index["release"], ids=ids)).decode(), end="")

if __name__ == "__main__":
    main(sys.argv[1])
