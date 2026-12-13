"""Sentetik pilot doğrulaması. Gerçek veri için yayın izni vermez."""
import math
import re
import unicodedata
from copy import deepcopy
from collections import Counter

TYPES = {"gezi", "lezzet", "akaryakit", "sarj"}
REQUIRED_TEXT = ("id", "source", "source_id", "name", "district_id", "district_name")
BLOCKED = {"rating", "review_count", "place_id", "maps_url", "source_url", "source_commit", "updated_at"}
ALLOWED = set(REQUIRED_TEXT) | {"province_code", "lat", "lon", "type"} | BLOCKED

def validate(record):
    if not isinstance(record, dict):
        return ["record_type"]
    errors = []
    if set(record) - ALLOWED:
        errors.append("unknown_fields")
    for key in REQUIRED_TEXT:
        v = record.get(key)
        if not isinstance(v, str) or not v.strip() or v != v.strip() or any(unicodedata.category(c) in ("Cc", "Cf", "Cs") for c in v):
            errors.append(key)
    if record.get("source") != "synthetic":
        errors.append("publication_permission")
    sid = record.get("source_id")
    if not isinstance(sid, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", sid) or record.get("id") != "synthetic:" + sid:
        errors.append("identity")
    t = record.get("type")
    if not isinstance(t, str) or t not in TYPES:
        errors.append("type")
    elif isinstance(sid, str) and not sid.startswith(t + "-"):
        if "identity" not in errors:
            errors.append("identity")
    p = record.get("province_code")
    if not isinstance(p, str) or not re.fullmatch(r"[0-9]{2}", p) or not 1 <= int(p) <= 81:
        errors.append("province_code")
    for key, low, high in (("lat", 35, 43), ("lon", 25, 46)):
        v = record.get(key)
        if type(v) not in (int, float) or not low <= v <= high or not math.isfinite(v):
            errors.append(key)
    for key in sorted(BLOCKED):
        if record.get(key) is not None:
            errors.append(key)
    return errors

def partition(records):
    if not isinstance(records, (list, tuple)):
        raise ValueError("Expected a list or tuple of records")
    counts = Counter(r["id"].casefold() for r in records if isinstance(r, dict) and r.get("source") == "synthetic" and isinstance(r.get("id"), str))
    accepted, rejected = [], []
    for i, r in enumerate(records):
        errors = validate(r)
        if isinstance(r, dict) and r.get("source") == "synthetic" and isinstance(r.get("id"), str) and counts[r["id"].casefold()] > 1:
            errors.append("duplicate_id")
        if errors:
            rejected.append({"index": i, "errors": errors})
        else:
            accepted.append(deepcopy(r))
    return accepted, rejected
