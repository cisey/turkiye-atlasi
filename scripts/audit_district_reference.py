"""Read-only TGA district candidate audit. Does not approve or export data."""
import argparse
import hashlib
import json
from pathlib import Path
from scripts.district_index import DistrictIndex, label

MAX_BYTES = 1024 * 1024
EXPECTED_CODES = {f"{n:02d}" for n in range(1, 82)}

def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate_json_key")
        obj[key] = value
    return obj

def parse_candidate(raw):
    if not isinstance(raw, bytes) or not 0 < len(raw) <= MAX_BYTES:
        raise ValueError("file_size")
    try:
        data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_object)
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError("invalid_json") from exc
    if not isinstance(data, list) or not data:
        raise ValueError("root_shape")
    rows, provinces, province_names, names = [], set(), set(), set()
    for province in data:
        if not isinstance(province, dict) or set(province) != {"il_kodu", "il_adi", "ilceler"}:
            raise ValueError("province_shape")
        p = province["il_kodu"]
        if type(p) is not int or not 1 <= p <= 81:
            raise ValueError("province_code")
        code = f"{p:02d}"
        name = label(province["il_adi"])
        if code in provinces or name in province_names:
            raise ValueError("duplicate_province")
        provinces.add(code)
        province_names.add(name)
        districts = province["ilceler"]
        if not isinstance(districts, list) or not districts:
            raise ValueError("district_list")
        for district in districts:
            if not isinstance(district, dict) or set(district) != {"ilce_kodu", "ilce_adi"}:
                raise ValueError("district_shape")
            d = district["ilce_kodu"]
            if type(d) is not int or not 1 <= d <= 9998:
                raise ValueError("district_code")
            dn = label(district["ilce_adi"])
            if (code, dn) in names:
                raise ValueError("duplicate_district_name")
            names.add((code, dn))
            rows.append(dict(province_code=code, province_name=province["il_adi"],
                             district_id=f"tga:{d}", district_name=district["ilce_adi"]))
    DistrictIndex(rows)  # globally unique code, valid labels
    return rows

def audit(raw):
    rows = parse_candidate(raw)
    codes = {r["province_code"] for r in rows}
    centers = sum(label(r["district_name"]) == "merkez" for r in rows)
    return dict(sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw),
                provinces=len(codes), districts=len(rows), merkez=centers,
                missing_province_codes=sorted(EXPECTED_CODES - codes),
                expected_scope_match=(codes == EXPECTED_CODES and len(rows) == 973 and centers == 51),
                publication_approved=False, independently_verified=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        with args.file.open("rb") as f:
            report = audit(f.read(MAX_BYTES + 1))
    except (OSError, ValueError) as exc:
        print(json.dumps({"error": str(exc), "publication_approved": False}))
        return 1
    print(json.dumps(report, sort_keys=True))
    return 0 if report["expected_scope_match"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
