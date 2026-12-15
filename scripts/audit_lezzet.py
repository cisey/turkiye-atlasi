import argparse
import json
from pathlib import Path
import math
import unicodedata
import re
from collections import Counter, defaultdict

PROVINCES = '''Adana Adıyaman Afyonkarahisar Ağrı Amasya Ankara Antalya Artvin Aydın Balıkesir Bilecik Bingöl Bitlis Bolu Burdur Bursa Çanakkale Çankırı Çorum Denizli Diyarbakır Edirne Elazığ Erzincan Erzurum Eskişehir Gaziantep Giresun Gümüşhane Hakkari Hatay Isparta Mersin İstanbul İzmir Kars Kastamonu Kayseri Kırklareli Kırşehir Kocaeli Konya Kütahya Malatya Manisa Kahramanmaraş Mardin Muğla Muş Nevşehir Niğde Ordu Rize Sakarya Samsun Siirt Sinop Sivas Tekirdağ Tokat Trabzon Tunceli Şanlıurfa Uşak Van Yozgat Zonguldak Aksaray Bayburt Karaman Kırıkkale Batman Şırnak Bartın Ardahan Iğdır Yalova Karabük Kilis Osmaniye Düzce'''.split()


def normalize(value):
    value = unicodedata.normalize('NFKD', value.strip().casefold().replace('ı', 'i'))
    return ''.join(c for c in value if not unicodedata.combining(c))


PROFILE_FIELDS = ("id", "n", "c", "e", "b", "p", "y", "s", "l", "t", "A", "S", "a", "m", "f", "u", "w")
ID_PATTERN = re.compile(r"0x[0-9a-f]{1,16}:0x[0-9a-f]{1,16}", re.I)

def coordinate_ok(value, low, high):
    return type(value) in (int, float) and low <= value <= high and math.isfinite(value)

def field_type(row, key):
    if key not in row:
        return "missing"
    v = row[key]
    if v is None:
        return "null"
    return type(v).__name__

def audit(root):
    files = sorted(root.glob("*.json"))
    report = {"files": len(files), "records": 0, "bytes": 0, "errors": [],
              "duplicate_ids": 0, "bad_coordinates": 0, "malformed_rows": 0,
              "null_coordinate_pairs": 0, "duplicate_locations": [],
              "coordinate_locations": [], "malformed_locations": [],
              "province_records": {}}
    seen, provinces = {}, set()
    profiles = defaultdict(Counter)
    empty_fields = Counter()
    field_sets = Counter()
    for path in files:
        try:
            raw = path.read_bytes()
            report["bytes"] += len(raw)
            data = json.loads(raw)
        except (ValueError, OSError, RecursionError) as exc:
            report["errors"].append(path.name + ": " + type(exc).__name__)
            continue
        if (not isinstance(data, dict) or type(data.get("schema_version")) is not int
                or data["schema_version"] != 2 or not isinstance(data.get("I"), list)
                or not isinstance(data.get("il"), str) or not data["il"].strip()):
            report["errors"].append(path.name + ": schema")
            continue
        province = normalize(data["il"])
        if province in provinces:
            report["errors"].append(path.name + ": duplicate province")
        provinces.add(province)
        if normalize(path.stem) != province:
            report["errors"].append(path.name + ": province filename mismatch")
        report["province_records"][province] = report["province_records"].get(province, 0) + len(data["I"])
        for index, row in enumerate(data["I"]):
            location = {"file": path.name, "index": index}
            report["records"] += 1
            if not isinstance(row, dict):
                report["malformed_rows"] += 1
                report["malformed_locations"].append(location)
                continue
            field_sets[",".join(sorted(row))] += 1
            for key in PROFILE_FIELDS:
                profiles[key][field_type(row, key)] += 1
                if row.get(key) == "":
                    empty_fields[key] += 1
            name = row.get("n")
            if not isinstance(name, str) or not name.strip():
                report["errors"].append(f"{path.name}:{index}: invalid name")
            ident = row.get("id")
            if not isinstance(ident, str) or not ID_PATTERN.fullmatch(ident):
                report["errors"].append(f"{path.name}:{index}: invalid id")
            else:
                ident_key = ident.casefold()
                if ident_key in seen:
                    report["duplicate_ids"] += 1
                    report["duplicate_locations"].append({"first": seen[ident_key], "repeat": location})
                else:
                    seen[ident_key] = location
            x, y = row.get("e"), row.get("b")
            if "e" in row and "b" in row and x is None and y is None:
                report["null_coordinate_pairs"] += 1
            if not coordinate_ok(x, 35, 43) or not coordinate_ok(y, 25, 46):
                report["bad_coordinates"] += 1
                report["coordinate_locations"].append(location)
    report["provinces"] = len(provinces)
    expected = {normalize(p) for p in PROVINCES}
    report["missing_provinces"] = sorted(expected - provinces)
    report["unexpected_provinces"] = sorted(provinces - expected)
    report["field_types"] = {key: dict(sorted(profiles[key].items())) for key in PROFILE_FIELDS}
    report["empty_fields"] = dict(sorted(empty_fields.items()))
    report["field_sets"] = dict(sorted(field_sets.items()))
    return report

def failed(result, expected=81):
    return bool(result["provinces"] != expected or result["files"] != expected
                or result["errors"] or result["duplicate_ids"]
                or result["bad_coordinates"] or result["malformed_rows"]
                or (expected == 81 and (result["missing_provinces"] or result["unexpected_provinces"])))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--expected", type=int, default=81)
    args = parser.parse_args()
    result = audit(args.directory)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(int(failed(result, args.expected)))
