"""V14A synthetic scale prototype. No real data ingestion or publication path."""
from collections import defaultdict
import argparse
import gzip
import hashlib
import json
import re
import resource
import time
import unicodedata

FORMAT = "atlas-synthetic-scale-v3"
KINDS = ("gezi", "lezzet", "akaryakit", "sarj")
CODES = tuple(f"{i:02d}" for i in range(1, 82))
ID = re.compile(r"synthetic:place:[0-9a-f]{32}")
MAX_ROOT = 100 * 1024
MAX_PART = 256 * 1024
MAX_FIRST_VIEW = 512 * 1024
# Root and province directory can both reach their individual budgets.
MAX_FIRST_PAGE = MAX_FIRST_VIEW - MAX_ROOT - MAX_PART
PAGE_SIZE = 250
MAX_RECORDS = 200_000
LOCK = {"format": FORMAT, "synthetic": True, "publication_approved": False}


def encode(doc):
    return (json.dumps(doc, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":"), allow_nan=False) + "\n").encode()


def decode(raw):
    """Strict canonical JSON parsing for untrusted synthetic package bytes."""
    require(isinstance(raw, bytes) and len(raw) <= MAX_PART, "part_budget")

    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "duplicate_json_key")
            result[key] = value
        return result

    def reject_constant(_):
        raise ValueError("json_constant")

    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                           parse_constant=reject_constant)
        require(encode(value) == raw, "part_encoding")
        return value
    except (RecursionError, UnicodeError, OverflowError) as exc:
        raise ValueError("json_encoding") from exc


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def bucket(pid):
    return digest(pid.encode())[:2]


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def generate(count, *, skew=False):
    """Deterministic invented coordinates and labels, not actual locations."""
    require(type(count) is int and 0 <= count <= MAX_RECORDS, "count")
    for i in range(count):
        code = "41" if skew and i % 10 != 0 else CODES[i % 81]
        kind = "sarj" if skew and i % 10 != 0 else KINDS[(i // 81) % 4]
        district = 1 if skew and i % 10 != 0 else 1 + (i // 324) % 4
        yield {"id": f"synthetic:place:{i + 1:032x}",
               "province_code": code, "type": kind,
               "district_id": f"demo-{code}-{district}",
               "name": f"Sentetik Ölçek {i + 1}",
               "lat": 40.0, "lon": 30.0,
               "synthetic": True, "publication_approved": False}


def valid_record(r):
    fields = {"id", "province_code", "type", "district_id", "name",
              "lat", "lon", "synthetic", "publication_approved"}
    require(isinstance(r, dict) and set(r) == fields, "record_schema")
    require(isinstance(r["id"], str) and ID.fullmatch(r["id"]), "record_id")
    require(r["province_code"] in CODES and r["type"] in KINDS, "record_scope")
    require(isinstance(r["district_id"], str) and
            re.fullmatch("demo-" + r["province_code"] + "-[1-4]", r["district_id"]),
            "record_district")
    require(isinstance(r["name"], str) and r["name"].startswith("Sentetik ") and
            len(r["name"]) <= 512 and r["name"] == r["name"].strip() and
            not any(unicodedata.category(c) in ("Cc", "Cf", "Cs", "Co", "Cn") for c in r["name"]),
            "record_name")
    require(type(r["lat"]) in (int, float) and 35 <= r["lat"] <= 43 and
            type(r["lon"]) in (int, float) and 25 <= r["lon"] <= 46, "record_coordinate")
    require(r["synthetic"] is True and r["publication_approved"] is False, "publication_lock")


def assemble(records):
    """Pure synthetic package assembly; no filesystem writes or external calls."""
    groups = defaultdict(list)
    seen = set()
    for row in records:
        valid_record(row)
        pid = row["id"]
        require(pid not in seen, "duplicate_id")
        seen.add(pid)
        require(len(seen) <= MAX_RECORDS, "count")
        groups[(row["province_code"], row["type"], row["district_id"])].append(dict(row))

    payload = {}
    identities = defaultdict(list)
    provinces = defaultdict(list)

    def put(path, doc, count):
        raw = encode(doc)
        require(path not in payload and len(raw) <= MAX_PART, "part_budget")
        payload[path] = raw
        return {"path": path, "sha256": digest(raw), "count": count}

    for (code, kind, district), rows in sorted(groups.items()):
        rows.sort(key=lambda r: r["id"])
        pages = []
        envelope = dict(LOCK, province=code, kind=kind, district=district, records=[])
        empty_size = len(encode(envelope))

        def chunks():
            chunk, size = [], empty_size
            limit = MAX_FIRST_PAGE
            for row in rows:
                row_size = len(encode(row)) - 1  # omit the standalone trailing newline
                require(empty_size + row_size <= limit, "single_record_budget")
                if chunk and (len(chunk) == PAGE_SIZE or size + 1 + row_size > limit):
                    yield chunk
                    chunk, size = [], empty_size
                    limit = MAX_PART
                size += row_size + bool(chunk)  # JSON separator between records
                chunk.append(row)
            if chunk:
                yield chunk

        for number, chunk in enumerate(chunks()):
            path = f"data/{code}/{kind}/{district}/{number:04d}.json"
            pages.append(put(path, dict(envelope, records=chunk), len(chunk)))
            for row in chunk:
                pid = row["id"]
                identities[bucket(pid)].append({"id": pid, "province": code, "kind": kind,
                                                "district": district, "page": path})
        provinces[code].append({"kind": kind, "district": district,
                                "count": len(rows), "pages": pages})

    province_dirs = {}
    for code, groups_for_code in sorted(provinces.items()):
        count = sum(g["count"] for g in groups_for_code)
        province_dirs[code] = put(f"provinces/{code}.json",
                                  dict(LOCK, province=code, groups=groups_for_code), count)

    identity_dirs = {}
    for prefix, entries in sorted(identities.items()):
        entries.sort(key=lambda e: e["id"])
        parts = []
        for offset in range(0, len(entries), PAGE_SIZE):
            chunk = entries[offset:offset + PAGE_SIZE]
            path = f"identity/{prefix}/{offset // PAGE_SIZE:04d}.json"
            parts.append(dict(put(path, dict(LOCK, bucket=prefix, entries=chunk), len(chunk)),
                              first=chunk[0]["id"], last=chunk[-1]["id"]))
        identity_dirs[prefix] = put(f"identity/{prefix}/index.json",
                                    dict(LOCK, bucket=prefix, parts=parts), len(entries))
    manifest = dict(LOCK, published_records=0, count=len(seen),
                    provinces=province_dirs, identity=identity_dirs)
    result = dict(manifest, release=digest(encode(manifest)))
    require(len(encode(result)) <= MAX_ROOT, "root_budget")
    return result, payload


def verify(index, payload):
    """Reject malformed input with a controlled ValueError."""
    try:
        return _verify(index, payload)
    except (KeyError, TypeError, AttributeError, RecursionError, UnicodeError, OverflowError) as exc:
        raise ValueError("package_schema") from exc


def _verify(index, payload):
    """Traverse every referenced file and compare independent record/identity coverage."""
    require(isinstance(payload, dict), "payload_schema")
    require(isinstance(index, dict) and set(index) ==
            set(LOCK) | {"published_records", "count", "provinces", "identity", "release"}, "root_schema")
    require(all(index[k] == v for k, v in LOCK.items()) and
            index["synthetic"] is True and index["publication_approved"] is False and
            type(index["published_records"]) is int and index["published_records"] == 0, "publication_lock")
    require(type(index["count"]) is int and 0 <= index["count"] <= MAX_RECORDS, "count")
    require(len(encode(index)) <= MAX_ROOT and
            digest(encode({k: v for k, v in index.items() if k != "release"})) == index["release"], "root_digest")
    require(isinstance(index["provinces"], dict) and isinstance(index["identity"], dict), "directory_schema")
    root_bytes = len(encode(index))
    visited, actual, located = set(), {}, {}

    def get(desc, path, extras=()):
        require(isinstance(desc, dict) and set(desc) == {"path", "sha256", "count"} | set(extras),
                "descriptor_schema")
        require(desc["path"] == path and path not in visited and path in payload, "descriptor_path")
        raw = payload[path]
        require(isinstance(raw, bytes) and len(raw) <= MAX_PART and digest(raw) == desc["sha256"],
                "part_digest")
        require(type(desc["count"]) is int and desc["count"] > 0, "descriptor_count")
        doc = decode(raw)
        require(isinstance(doc, dict) and encode(doc) == raw and
                doc.get("format") == FORMAT and doc.get("synthetic") is True and
                doc.get("publication_approved") is False, "part_schema")
        visited.add(path)
        return doc

    for code, desc in index["provinces"].items():
        require(code in CODES, "province_code")
        doc = get(desc, f"provinces/{code}.json")
        require(set(doc) == set(LOCK) | {"province", "groups"} and doc["province"] == code
                and isinstance(doc["groups"], list), "province_schema")
        total, groups_seen = 0, set()
        for group in doc["groups"]:
            require(isinstance(group, dict) and set(group) == {"kind", "district", "count", "pages"},
                    "group_schema")
            kind, district = group["kind"], group["district"]
            require(kind in KINDS and isinstance(district, str) and
                    re.fullmatch(f"demo-{code}-[1-4]", district) and
                    (kind, district) not in groups_seen and isinstance(group["pages"], list), "group_scope")
            groups_seen.add((kind, district))
            group_count, previous = 0, ""
            for n, page in enumerate(group["pages"]):
                path = f"data/{code}/{kind}/{district}/{n:04d}.json"
                part = get(page, path)
                if n == 0:
                    require(root_bytes + len(payload[desc["path"]]) + len(payload[path])
                            <= MAX_FIRST_VIEW, "first_view_budget")
                require(set(part) == set(LOCK) | {"province", "kind", "district", "records"} and
                        (part["province"], part["kind"], part["district"]) == (code, kind, district) and
                        isinstance(part["records"], list) and
                        0 < len(part["records"]) == page["count"] <= PAGE_SIZE, "page_schema")
                for row in part["records"]:
                    valid_record(row)
                    pid = row["id"]
                    require(pid > previous and pid not in actual and
                            (row["province_code"], row["type"], row["district_id"]) ==
                            (code, kind, district), "page_identity")
                    previous = pid
                    actual[pid] = (code, kind, district, path)
                group_count += page["count"]
            require(type(group["count"]) is int and group_count == group["count"] > 0, "group_count")
            total += group_count
        require(total == desc["count"], "province_count")

    for prefix, desc in index["identity"].items():
        require(re.fullmatch("[0-9a-f]{2}", prefix), "bucket_name")
        doc = get(desc, f"identity/{prefix}/index.json")
        require(set(doc) == set(LOCK) | {"bucket", "parts"} and doc["bucket"] == prefix and
                isinstance(doc["parts"], list), "bucket_schema")
        total, previous = 0, ""
        for n, part_desc in enumerate(doc["parts"]):
            part = get(part_desc, f"identity/{prefix}/{n:04d}.json", ("first", "last"))
            require(set(part) == set(LOCK) | {"bucket", "entries"} and part["bucket"] == prefix and
                    isinstance(part["entries"], list) and
                    0 < len(part["entries"]) == part_desc["count"] <= PAGE_SIZE, "identity_part")
            for entry in part["entries"]:
                require(isinstance(entry, dict) and set(entry) == {"id", "province", "kind", "district", "page"},
                        "entry_schema")
                pid = entry["id"]
                require(isinstance(pid, str) and ID.fullmatch(pid) and bucket(pid) == prefix and
                        pid > previous and pid not in located, "entry_identity")
                previous = pid
                target = (entry["province"], entry["kind"], entry["district"], entry["page"])
                require(actual.get(pid) == target, "entry_target")
                located[pid] = target
            require(part_desc["first"] == part["entries"][0]["id"] and
                    part_desc["last"] == previous, "entry_range")
            total += part_desc["count"]
        require(total == desc["count"], "bucket_count")

    require(visited == set(payload) and actual == located and
            len(actual) == index["count"], "coverage")
    return len(actual)


def benchmark(count, *, skew=False):
    started = time.perf_counter()
    index, payload = assemble(generate(count, skew=skew))
    build_s = time.perf_counter() - started
    started = time.perf_counter()
    verified = verify(index, payload)
    verify_s = time.perf_counter() - started
    root = encode(index)
    sizes = [len(raw) for raw in payload.values()]
    # Worst first page across all populated province/district/type groups.
    first_bytes = max((len(root) + len(payload[d["path"]]) + len(payload[g["pages"][0]["path"]])
                       for d in index["provinces"].values()
                       for g in json.loads(payload[d["path"]])["groups"]), default=len(root))
    require(first_bytes <= MAX_FIRST_VIEW, "first_view_budget")
    return {"first_view_max_raw_bytes": first_bytes, "first_view_json_requests": 3 if verified else 1,
            "records": verified, "provinces": len(index["provinces"]),
            "root_bytes": len(root), "root_gzip_bytes": len(gzip.compress(root, mtime=0)),
            "files": len(payload), "max_part_bytes": max(sizes, default=0),
            "total_raw_bytes": len(root) + sum(sizes),
            "build_seconds": round(build_s, 3), "verify_seconds": round(verify_s, 3),
            "peak_rss_kib_linux": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "release": index["release"], "skew": skew, "synthetic": True, "published_records": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, choices=(10_000, 200_000), default=10_000)
    parser.add_argument("--skew", action="store_true")
    args = parser.parse_args()
    print(json.dumps(benchmark(args.count, skew=args.skew), sort_keys=True))


if __name__ == "__main__":
    main()
