"""Build a bounded, release-bound synthetic corridor sidecar from verified V3 pages."""
import argparse
import math
from pathlib import Path
from scripts.scale_preview import verify, decode, encode, digest, require, MAX_PART
from scripts.scale_release import root_path, read_release

FORMAT = "atlas-synthetic-corridor-v1"
SCALE = 100_000


def build(index, payload):
    """No coordinates from external sources; page bounds rounded outward."""
    verify(index, payload)
    pages = []
    for code, desc in sorted(index["provinces"].items()):
        directory = decode(payload[desc["path"]])
        for group in directory["groups"]:
            for n, descriptor in enumerate(group["pages"]):
                rows = decode(payload[descriptor["path"]])["records"]
                lat = [r["lat"] for r in rows]
                lon = [r["lon"] for r in rows]
                pages.append([code, group["kind"], group["district"], n, len(rows),
                              math.floor(min(lat)*SCALE), math.floor(min(lon)*SCALE),
                              math.ceil(max(lat)*SCALE), math.ceil(max(lon)*SCALE)])
    pages.sort(key=lambda p: tuple(p[:4]))
    doc = {"format": FORMAT, "synthetic": True, "publication_approved": False,
           "release": index["release"], "count": index["count"], "pages": pages}
    raw = encode(doc)
    require(len(raw) <= MAX_PART, "corridor_index_budget")
    return raw


def verify_sidecar(raw, index, payload):
    require(isinstance(raw, bytes) and len(raw) <= MAX_PART, "corridor_index_budget")
    require(raw == build(index, payload), "corridor_index_mismatch")
    return digest(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("release")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    root = root_path(args.root)
    index, payload = read_release(root / "releases" / args.release, args.release)
    require(args.output.name == "corridor-index.json", "corridor_filename")
    # Separate from the immutable V3 release directory; no pointer change.
    require(args.output.resolve().parent == root.resolve(), "corridor_output")
    raw = build(index, payload)
    with args.output.open("xb") as stream:
        stream.write(raw)
    print(encode({"release": index["release"], "sha256": digest(raw),
                  "bytes": len(raw), "pages": len(decode(raw)["pages"]),
                  "publication_approved": False}).decode().strip())


if __name__ == "__main__":
    main()
