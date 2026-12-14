"""Write a verified V4 fixture only into a fresh caller-owned temporary directory."""
import argparse
from pathlib import Path
import descriptor_contract as v4
from scripts import scale_preview as v3

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--count", type=int, choices=(10000, 200000), default=10000)
    parser.add_argument("--skew", action="store_true")
    args = parser.parse_args()
    root = args.root
    if any(p.is_symlink() for p in root.parents):
        raise ValueError("fixture_symlink")
    if root.name != "scale-v4-data" or root.exists() or root.is_symlink():
        raise ValueError("fixture_directory")
    index, payload = v4.upgrade(*v3.assemble(v3.generate(args.count, skew=args.skew)))
    v4.verify(index, payload)
    root.mkdir()
    release = root / "releases" / index["release"]
    for path, raw in payload.items():
        target = release / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    (root / "index.json").write_bytes(v4.encode(index))
    print("V4 FIXTURE", index["count"], index["release"])
