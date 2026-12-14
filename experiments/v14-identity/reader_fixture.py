"""Write a verified V4 fixture only into a fresh caller-owned temporary directory."""
import sys
from pathlib import Path
import descriptor_contract as v4
from scripts import scale_preview as v3

if __name__ == "__main__":
    root = Path(sys.argv[1])
    if root.name != "scale-v4-data" or root.exists() or root.is_symlink():
        raise ValueError("fixture_directory")
    index, payload = v4.upgrade(*v3.assemble(v3.generate(10000)))
    v4.verify(index, payload)
    root.mkdir()
    (root / "index.json").write_bytes(v4.encode(index))
    release = root / "releases" / index["release"]
    for path, raw in payload.items():
        target = release / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
