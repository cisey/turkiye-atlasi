"""V14-012 isolated synthetic discovery sidecar; no network or real data.

Name prefix search (minimum 2 normalized code points, excluding synthetic
label) and one-degree spatial cells. Every active identity occurs exactly
once in each index. Bounded, explicit candidate pages; no country-wide
client download, no production integration.
"""
from collections import defaultdict
import math
import unicodedata

from scripts import scale_preview as v3

FORMAT = "atlas-synthetic-discovery-v1"
LOCK = dict(format=FORMAT, synthetic=True, publication_approved=False)
RANGE_LENGTH = 16


def normalize(value):
    v3.require(isinstance(value, str), "search_text")
    return "".join(c for c in unicodedata.normalize("NFD", value.lower())
                   if not unicodedata.category(c).startswith("M")).replace("ı", "i").strip()


def name_key(name):
    return normalize(name.removeprefix("Sentetik "))


def name_bucket(key):
    return v3.digest(key[:2].encode())[:2]


def cell(lat, lon):
    # Last cell includes the maximum coordinate; all other cells half-open.
    return f"{min(7, math.floor(lat-35)):02d}-{min(20, math.floor(lon-25)):02d}"


def rows_from(index, payload):
    v3.verify(index, payload)
    for path, raw in sorted(payload.items()):
        if path.startswith("data/"):
            yield from v3.decode(raw)["records"]


def assemble(index, payload):
    names, cells = defaultdict(list), defaultdict(list)
    for r in rows_from(index, payload):
        key = name_key(r["name"])
        common = dict(id=r["id"], province=r["province_code"], kind=r["type"])
        names[name_bucket(key)].append(dict(common, key=key))
        cells[cell(r["lat"], r["lon"])].append(dict(common, lat=r["lat"], lon=r["lon"]))

    files = {}

    def put(path, doc, count):
        raw = v3.encode(doc)
        v3.require(path not in files and len(raw) <= v3.MAX_PART, "discovery_part_budget")
        files[path] = raw
        return dict(path=path, sha256=v3.digest(raw), count=count)

    def directory(mode, groups):
        result = {}
        for group, entries in sorted(groups.items()):
            is_name = mode == "names"
            entries.sort(key=(lambda e: (e["key"], e["id"])) if is_name else (lambda e: e["id"]))
            envelope = dict(LOCK, mode=mode, group=group, entries=[])
            empty = len(v3.encode(envelope))
            pages = []
            chunk, size = [], empty

            def emit():
                path = f"{mode}/{group}/{len(pages):04d}.json"
                desc = put(path, dict(envelope, entries=chunk), len(chunk))
                if is_name:
                    desc.update(first=chunk[0]["key"][:RANGE_LENGTH], last=chunk[-1]["key"][:RANGE_LENGTH])
                pages.append(desc)

            for entry in entries:
                n = len(v3.encode(entry))-1
                v3.require(empty+n <= v3.MAX_PART, "discovery_entry_budget")
                if chunk and (len(chunk) == v3.PAGE_SIZE or size+1+n > v3.MAX_PART):
                    emit()
                    chunk, size = [], empty
                size += n + bool(chunk)
                chunk.append(entry)
            if chunk:
                emit()
            result[group] = put(f"{mode}/{group}/index.json",
                                dict(LOCK, mode=mode, group=group, pages=pages), len(entries))
        return result

    root = dict(LOCK, data_release=index["release"], count=index["count"],
                names=directory("names", names), cells=directory("cells", cells))
    root["release"] = v3.digest(v3.encode(root))
    v3.require(len(v3.encode(root)) <= v3.MAX_ROOT, "discovery_root_budget")
    return root, files


def verify(root, files, index, payload):
    """Full deterministic reconstruction; detects stale/missing/extra entries."""
    v3.require(isinstance(root, dict) and isinstance(files, dict), "discovery_schema")
    expected, expected_files = assemble(index, payload)
    v3.require(root == expected and files == expected_files, "discovery_mismatch")
    return root["count"]


def name_plan(root, query):
    key = normalize(query)
    v3.require(2 <= len(key) <= 120, "search_query_length")
    group = name_bucket(key)
    return key, root["names"].get(group)


def candidate_name_pages(directory, key):
    # Compare bounded prefixes, not full strings. Equal/truncated ranges can
    # overlap; never skip such pages. Actual prefix filtering is mandatory.
    probe = key[:RANGE_LENGTH]
    return [d for d in directory["pages"]
            if d["last"] >= probe and (d["first"] <= probe or d["first"].startswith(probe))]


def bbox_plan(root, south, west, north, east):
    v3.require(all(type(v) in (int,float) and math.isfinite(v) for v in (south,west,north,east))
               and 35 <= south <= north <= 43 and 25 <= west <= east <= 46, "bbox_bounds")
    first = cell(south,west)
    last = cell(north,east)
    y0,x0 = map(int,first.split("-"))
    y1,x1 = map(int,last.split("-"))
    return [root["cells"][key] for y in range(y0,y1+1) for x in range(x0,x1+1)
            if (key := f"{y:02d}-{x:02d}") in root["cells"]]
