"""Read-only schema drift audit. Never creates publishable records."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re

CONTRACT = Path(__file__).resolve().parents[1] / "docs/contracts/source-v1.json"

def type_matches(value, kind):
    if kind == "number":
        return type(value) is int or (type(value) is float and math.isfinite(value))
    return {"string": type(value) is str, "integer": type(value) is int,
            "array": type(value) is list, "null": value is None}.get(kind, False)

def field_ok(value, rule):
    if not any(type_matches(value, t) for t in rule["types"]):
        return False
    if rule.get("nonblank") and (not isinstance(value, str) or not value.strip()):
        return False
    if "enum" in rule and value not in rule["enum"]:
        return False
    if "pattern" in rule and (not isinstance(value, str) or not re.fullmatch(rule["pattern"], value)):
        return False
    if "items" in rule and not all(type_matches(v, rule["items"]) for v in value):
        return False
    return True

def object_errors(obj, required, optional, other_keys=()):
    if not isinstance(obj, dict):
        return ["object_type"]
    errors = []
    for key, rule in required.items():
        if key not in obj:
            errors.append("missing:" + key)
        elif not field_ok(obj[key], rule):
            errors.append("invalid:" + key)
    for key, rule in optional.items():
        if key in obj and not field_ok(obj[key], rule):
            errors.append("invalid:" + key)
    if set(obj) - set(required) - set(optional) - set(other_keys):
        errors.append("unknown_fields")
    return errors

def inspect(root, spec):
    files = sorted(root.glob(spec["path"]))
    counts = Counter()
    samples = []
    main_records = extra_records = 0
    def record_errors(errors, filename=None, index=None):
        counts.update(errors)
        if errors and len(samples) < 20:
            samples.append({"file": filename, "index": index, "errors": errors})
    if len(files) != spec["files"]:
        record_errors(["file_count"])
    for path in files:
        try:
            data = json.loads(path.read_bytes())
        except (OSError, ValueError, RecursionError):
            record_errors(["invalid_json"], path.name)
            continue
        if "root" in spec:
            rule = spec["root"]
            errors = object_errors(data, rule["required"], {}, rule["other_keys"])
            if errors:
                record_errors(errors, path.name)
                continue
            main = data[rule["rows"]]
            if not isinstance(main, list):
                record_errors(["root_not_array"], path.name)
                continue
            extra = []
            for key in rule.get("extra_rows", []):
                if key not in data:
                    continue
                if not isinstance(data[key], list):
                    record_errors(["invalid:" + key], path.name)
                    continue
                extra.extend(data[key])
        else:
            if not isinstance(data, list):
                record_errors(["root_not_array"], path.name)
                continue
            main, extra = data, []
        main_records += len(main)
        extra_records += len(extra)
        seen_ids = set()
        for index, row in enumerate(main + extra):
            errors = object_errors(row, spec["required"], spec["optional"])
            if "id" in spec["required"] and isinstance(row, dict) and field_ok(row.get("id"), spec["required"]["id"]) and isinstance(row["id"], (str, int)):
                ident = row["id"]
                if ident in seen_ids:
                    errors.append("duplicate_id")
                seen_ids.add(ident)
            record_errors(errors, path.name, index)
    # Main and extra arrays use independently reviewed pinned counts.
    if main_records != spec["baseline_records"]:
        record_errors(["baseline_count_changed"])
    if "baseline_extra_records" in spec and extra_records != spec["baseline_extra_records"]:
        record_errors(["baseline_extra_count_changed"])
    return {"files": len(files), "records": main_records + extra_records,
            "main_records": main_records, "extra_records": extra_records,
            "errors": dict(sorted(counts.items())), "sample_locations": samples,
            "schema_ok": not counts, "publication_allowed": False}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset")
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    spec = contract["datasets"].get(args.dataset)
    if spec is None:
        parser.error("unknown dataset")
    result = inspect(args.directory, spec)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["schema_ok"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
