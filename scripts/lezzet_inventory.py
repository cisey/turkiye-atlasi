"""V15 read-only Lezzet inventory. Reports metadata and counts, never row values."""
import argparse
from collections import Counter
import json
import hashlib
from pathlib import PurePosixPath
import re

from scripts.audit_lezzet import PROVINCES, normalize, PROFILE_FIELDS, ID_PATTERN, coordinate_ok
from scripts.source_ingestion import MAX_BYTES, rows_for, reject_constant
from scripts.publication_policy import unique
from scripts.source_provenance import git, SHA

PREFIX = "data/iller/"


def inventory(root, commit, expected=PROVINCES):
    if not isinstance(commit, str) or not SHA.fullmatch(commit):
        raise ValueError("commit_pin_required")
    if git(root, "rev-parse", "--verify", commit + "^{commit}").strip().decode("ascii") != commit:
        raise ValueError("commit_mismatch")
    entries = git(root, "ls-tree", "-r", "-z", commit, "--", PREFIX)
    files, provinces, identities = [], set(), Counter()
    totals, fields, missing = Counter(), Counter(), Counter()
    known = set(PROFILE_FIELDS)
    expected_names = {normalize(p) for p in expected}
    for entry in entries.split(b"\0"):
        if not entry:
            continue
        meta, path_bytes = entry.split(b"\t", 1)
        path = path_bytes.decode("utf-8")
        if not path.endswith(".json"):
            continue
        match = re.fullmatch(rb"100(?:644|755) blob ([0-9a-f]{40})", meta)
        if not match or not path.startswith(PREFIX) or len(PurePosixPath(path).parts) != 3:
            raise ValueError("unexpected_json_path_or_mode")
        blob = match.group(1).decode("ascii")
        size = int(git(root, "cat-file", "-s", blob))
        if not 0 < size <= MAX_BYTES:
            raise ValueError("snapshot_size")
        raw = git(root, "cat-file", "blob", blob)
        if len(raw) != size:
            raise ValueError("snapshot_size_mismatch")
        doc = json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=reject_constant)
        province, rows = rows_for("lezzet", doc)
        province = normalize(province)
        if province in provinces or normalize(PurePosixPath(path).stem) != province or province not in expected_names:
            raise ValueError("province_file_mismatch")
        provinces.add(province)
        counts = {"I": len(doc["I"]), "ek": len(doc.get("ek", []))}
        totals.update(counts)
        totals["bytes"] += size
        files.append({"path": path, "blob": blob, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": size, **counts})
        for row in rows:
            if not isinstance(row, dict):
                totals["malformed_rows"] += 1
                continue
            totals["object_rows"] += 1
            for key in known:
                if key in row:
                    fields[key] += 1
                else:
                    missing[key] += 1
            if set(row) - known:
                totals["rows_with_unknown_fields"] += 1
                totals["unknown_field_occurrences"] += len(set(row) - known)
            ident = row.get("id")
            if not isinstance(ident, str) or not ID_PATTERN.fullmatch(ident):
                totals["invalid_ids"] += 1
            else:
                identities[":".join(hex(int(v, 16)) for v in ident.split(":"))] += 1
            if not coordinate_ok(row.get("e"), 35, 43) or not coordinate_ok(row.get("b"), 25, 46):
                totals["bad_coordinates"] += 1
    if provinces != expected_names or len(files) != len(expected_names):
        raise ValueError("province_coverage")
    for k in ("I", "ek", "bytes", "object_rows", "malformed_rows", "invalid_ids",
              "bad_coordinates", "rows_with_unknown_fields", "unknown_field_occurrences"):
        totals[k] += 0
    totals["duplicate_rows"] = sum(n for n in identities.values() if n > 1)
    totals["duplicate_excess"] = sum(n - 1 for n in identities.values() if n > 1)
    totals["total"] = totals["I"] + totals["ek"]
    return {"commit": commit, "province_count": len(provinces), "files": files,
            "totals": dict(totals), "known_field_present": {k: fields[k] for k in sorted(known)},
            "known_field_missing": {k: missing[k] for k in sorted(known)},
            "quality_pass": not any(totals[k] for k in ("malformed_rows", "invalid_ids", "bad_coordinates", "duplicate_rows", "unknown_field_occurrences")) and not any(missing.values()),
            "location_verified": False, "publication_approved": False, "publication_lock": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root")
    parser.add_argument("commit")
    args = parser.parse_args()
    try:
        result = inventory(args.root, args.commit)
    except (ValueError, OSError, RecursionError):
        print("Inventory failed: source shape, pin or coverage error")
        return 1
    print(json.dumps(result, ensure_ascii=True, sort_keys=True))
    # A completed diagnostic is not a clean quality result.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
