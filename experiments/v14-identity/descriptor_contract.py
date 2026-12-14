"""V14C staged V4 identity contract. V3 data/province bytes remain unchanged.

V4 root and identity shards authenticate the page descriptor directly.
The existing V3 verifier is reused for global uniqueness and coverage.
No filesystem write, deployment, client switch, or real data.
"""
import json
import re
from scripts import scale_preview as v3

FORMAT = "atlas-synthetic-scale-v4"
HEX = re.compile(r"[a-f0-9]{64}")
require = v3.require
encode = v3.encode
digest = v3.digest


def seal(index):
    return dict(index, release=digest(encode({k:v for k,v in index.items() if k != "release"})))


def decode(raw):
    require(isinstance(raw, bytes) and len(raw) <= v3.MAX_PART, "part_budget")
    doc = v3.decode(raw)
    require(isinstance(doc, dict) and encode(doc) == raw, "part_encoding")
    return doc


def replace_hash(desc, raw):
    require(len(raw) <= v3.MAX_PART, "part_budget")
    return dict(desc, sha256=digest(raw))


def page_descriptors(index, payload):
    result = {}
    require(isinstance(index.get("provinces"), dict) and isinstance(payload, dict), "directory_schema")
    for code, province in index["provinces"].items():
        require(code in v3.CODES and isinstance(province, dict) and
                set(province) == {"path", "sha256", "count"} and
                province["path"] == f"provinces/{code}.json" and
                province["path"] in payload, "province_descriptor")
        raw = payload[province["path"]]
        require(isinstance(raw, bytes) and len(raw) <= v3.MAX_PART and
                digest(raw) == province["sha256"], "part_digest")
        doc = decode(raw)
        require(set(doc) == set(v3.LOCK) | {"province", "groups"} and
                doc["province"] == code and doc["format"] == v3.FORMAT and
                doc["synthetic"] is True and doc["publication_approved"] is False and
                isinstance(doc["groups"], list), "province_schema")
        for group in doc["groups"]:
            require(isinstance(group, dict) and set(group) == {"kind", "district", "count", "pages"} and
                    isinstance(group["pages"], list), "group_schema")
            for page in group["pages"]:
                require(isinstance(page, dict) and set(page) == {"path", "sha256", "count"} and
                        isinstance(page["path"], str) and page["path"] not in result, "page_descriptor")
                result[page["path"]] = page
    return result


def upgrade(index, payload):
    """Upgrade an already globally verified V3 package without modifying its bytes."""
    v3.verify(index, payload)
    pages = page_descriptors(index, payload)
    output = dict(payload)
    identity = {}
    for prefix, desc in index["identity"].items():
        directory = decode(payload[desc["path"]])
        parts = []
        for part in directory["parts"]:
            doc = decode(payload[part["path"]])
            entries = []
            for entry in doc["entries"]:
                target = pages[entry["page"]]
                entries.append(dict(entry, page_sha256=target["sha256"], page_count=target["count"]))
            raw = encode(dict(doc, format=FORMAT, entries=entries))
            output[part["path"]] = raw
            parts.append(replace_hash(part, raw))
        raw = encode(dict(directory, format=FORMAT, parts=parts))
        output[desc["path"]] = raw
        identity[prefix] = replace_hash(desc, raw)
    upgraded = seal(dict(index, format=FORMAT, identity=identity))
    require(len(encode(upgraded)) <= v3.MAX_ROOT, "root_budget")
    return upgraded, output


def verify(index, payload):
    try:
        return _verify(index, payload)
    except (KeyError, TypeError, AttributeError, RecursionError, UnicodeError, OverflowError) as exc:
        raise ValueError("package_schema") from exc


def _verify(index, payload):
    """Authenticate V4 identity tree; independently compare every page descriptor.

    Project to V3 and apply its full verifier, including record scope, duplicate
    IDs, bucket membership, ordered ranges, paths, hashes and exact coverage.
    No V4 descriptor is trusted merely because it can be projected.
    """
    require(isinstance(index, dict) and set(index) == set(v3.LOCK) | {"published_records", "count", "provinces", "identity", "release"} and
            isinstance(index["provinces"], dict) and isinstance(index["identity"], dict) and
            isinstance(payload, dict) and index.get("format") == FORMAT and
            index.get("synthetic") is True and index.get("publication_approved") is False and
            type(index.get("published_records")) is int and index["published_records"] == 0, "root_schema")
    require(len(encode(index)) <= v3.MAX_ROOT and seal(index) == index, "root_digest")
    pages = page_descriptors(index, payload)
    projected = dict(payload)
    identity = {}

    def get(desc, expected):
        require(isinstance(desc, dict) and desc.get("path") == expected and
                expected in payload, "descriptor_path")
        raw = payload[expected]
        require(isinstance(raw, bytes) and digest(raw) == desc.get("sha256"), "part_digest")
        doc = decode(raw)
        require(doc.get("format") == FORMAT and doc.get("synthetic") is True and
                doc.get("publication_approved") is False, "part_lock")
        return doc

    for prefix, desc in index["identity"].items():
        require(isinstance(prefix, str) and re.fullmatch("[a-f0-9]{2}", prefix), "bucket_name")
        directory = get(desc, f"identity/{prefix}/index.json")
        parts = []
        for n, part in enumerate(directory["parts"]):
            doc = get(part, f"identity/{prefix}/{n:04d}.json")
            entries = []
            for entry in doc["entries"]:
                require(isinstance(entry, dict) and set(entry) ==
                        {"id","province","kind","district","page","page_sha256","page_count"}, "entry_schema")
                page = pages.get(entry["page"])
                require(page is not None and isinstance(entry["page_sha256"], str) and
                        HEX.fullmatch(entry["page_sha256"]) and type(entry["page_count"]) is int and
                        0 < entry["page_count"] <= v3.PAGE_SIZE and
                        entry["page_sha256"] == page["sha256"] and entry["page_count"] == page["count"],
                        "identity_descriptor_mismatch")
                entries.append({k:v for k,v in entry.items() if k not in ("page_sha256","page_count")})
            raw = encode(dict(doc, format=v3.FORMAT, entries=entries))
            projected[part["path"]] = raw
            parts.append(replace_hash(part, raw))
        raw = encode(dict(directory, format=v3.FORMAT, parts=parts))
        projected[desc["path"]] = raw
        identity[prefix] = replace_hash(desc, raw)
    legacy = seal(dict(index, format=v3.FORMAT, identity=identity))
    return v3.verify(legacy, projected)


def measure(count, skew=False):
    old, old_payload = v3.assemble(v3.generate(count, skew=skew))
    index, payload = upgrade(old, old_payload)
    verified = verify(index, payload)
    old_bytes = len(encode(old)) + sum(map(len, old_payload.values()))
    new_bytes = len(encode(index)) + sum(map(len, payload.values()))
    return {"records": verified, "skew": skew, "root_bytes": len(encode(index)),
            "max_part_bytes": max(map(len, payload.values()), default=0),
            "total_raw_bytes": new_bytes, "added_bytes": new_bytes-old_bytes,
            "release": index["release"], "synthetic": True, "published_records": 0}


if __name__ == "__main__":
    for count, skew in ((10000,False),(200000,False),(200000,True)):
        print("SCALE_V4 "+json.dumps(measure(count, skew), sort_keys=True), flush=True)
