"""Sentetik pilot için ortak kayıt doğrulama; gerçek veri yayını kapalı."""
import math
from collections import Counter

TYPES = {"gezi", "lezzet", "akaryakit", "sarj"}

def validate(record):
    errors = []
    for key in ("id", "source", "source_id", "name", "district_id", "district_name"):
        if not isinstance(record.get(key), str) or not record[key].strip():
            errors.append(key)
    if record.get("source") != "synthetic":
        errors.append("publication_permission")
    if record.get("id") != "synthetic:" + str(record.get("source_id")):
        errors.append("identity")
    if record.get("type") not in TYPES:
        errors.append("type")
    p = record.get("province_code")
    if not isinstance(p, str) or len(p) != 2 or not p.isascii() or not p.isdigit() or not 1 <= int(p) <= 81:
        errors.append("province_code")
    for key, low, high in (("lat", 35, 43), ("lon", 25, 46)):
        v = record.get(key)
        if type(v) not in (int, float) or not math.isfinite(v) or not low <= v <= high:
            errors.append(key)
    for key in ("rating", "review_count", "place_id", "maps_url"):
        if record.get(key) is not None:
            errors.append(key)
    return errors

def partition(records):
    counts = Counter(r.get("id") for r in records if isinstance(r.get("id"), str))
    accepted, rejected = [], []
    for i, r in enumerate(records):
        errors = validate(r)
        if isinstance(r.get("id"), str) and counts[r["id"]] > 1:
            errors.append("duplicate_id")
        if errors:
            rejected.append({"index": i, "errors": errors})
        else:
            accepted.append(r)
    return accepted, rejected
