"""Pure administrative-name matching. No source approval or geographic inference."""
import re
import unicodedata
from collections import defaultdict

def normalize(value):
    if not isinstance(value, str) or any(unicodedata.category(c).startswith("C") for c in value):
        raise ValueError("invalid_label")
    # Turkish casing; keep diacritics. ASCII variants require explicit aliases.
    value = unicodedata.normalize("NFC", value).translate(str.maketrans("Iİ", "ıi")).lower()
    return " ".join(value.split())

def label(value):
    key = normalize(value)
    if not key:
        raise ValueError("empty_label")
    return key

# Source-specific spelling seen in the pinned fuel/charge source profiles.
# This is an administrative label decision, not a POI or publication approval.
# Match only when the supplied reference independently confirms code and name.
PROVINCE_ALIASES = {
    ("yakit_sarj_atlasi", label("HAKKARİ")): ("30", label("Hakkâri")),
}

class DistrictIndex:
    """Index an externally supplied table; matching does not authorize publication.

    Rows: province_code, province_name, district_id, district_name.
    Aliases: source, province_code, district_id, alias (district labels only).
    IDs are opaque strings within the selected table's namespace.
    """
    def __init__(self, rows, aliases=()):
        self.provinces = {}
        self.province_names = defaultdict(set)
        self.districts = {}
        self.names = defaultdict(set)
        self.aliases = defaultdict(set)
        for row in rows:
            if not isinstance(row, dict) or not {"province_code", "province_name", "district_id", "district_name"} <= row.keys():
                raise ValueError("district_row_shape")
            code, province = row["province_code"], label(row["province_name"])
            did, district = row["district_id"], label(row["district_name"])
            if not isinstance(code, str) or not re.fullmatch(r"[0-9]{2}", code) or not 1 <= int(code) <= 81:
                raise ValueError("province_code")
            if not isinstance(did, str) or not did or did.strip() != did or any(unicodedata.category(c).startswith("C") for c in did):
                raise ValueError("district_id")
            if code in self.provinces and self.provinces[code] != province:
                raise ValueError("province_conflict")
            if did in self.districts:
                raise ValueError("duplicate_district_id")
            self.provinces[code] = province
            self.province_names[province].add(code)
            self.districts[did] = (code, row["district_name"])
            self.names[code, district].add(did)
        for row in aliases:
            if not isinstance(row, dict) or not {"source", "province_code", "district_id", "alias"} <= row.keys():
                raise ValueError("alias_row_shape")
            source, code, did = row["source"], row["province_code"], row["district_id"]
            if not isinstance(source, str) or not source.strip() or not isinstance(code, str) or not isinstance(did, str) or did not in self.districts or self.districts[did][0] != code:
                raise ValueError("invalid_alias_target")
            self.aliases[source, code, label(row["alias"])].add(did)

    def resolve(self, province, district, *, source=None):
        result = dict(status="unknown_province", province_code=None, district_id=None, district_name=None)
        try:
            p = label(province)
        except ValueError:
            return dict(result, status="invalid_province")
        canonical_codes = self.province_names.get(p, set())
        codes = set(canonical_codes)
        alias = PROVINCE_ALIASES.get((source, p)) if isinstance(source, str) else None
        if alias is not None:
            alias_code, expected_name = alias
            if self.provinces.get(alias_code) == expected_name:
                codes.add(alias_code)
        if len(codes) != 1:
            return dict(result, status="ambiguous_province" if codes else "unknown_province")
        code = next(iter(codes))
        result["province_code"] = code
        if district is None:
            return dict(result, status="missing_district")
        try:
            d = normalize(district)
        except ValueError:
            return dict(result, status="invalid_district")
        if not d:
            return dict(result, status="missing_district")
        canonical = self.names.get((code, d), set())
        aliases = self.aliases.get((source, code, d), set()) if isinstance(source, str) else set()
        candidates = canonical | aliases
        if len(candidates) != 1:
            return dict(result, status="ambiguous_district" if candidates else "unknown_district")
        did = next(iter(candidates))
        return dict(result, status="exact" if did in canonical and code in canonical_codes else "alias",
                    district_id=did, district_name=self.districts[did][1])
