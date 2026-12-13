"""Toplu sentetik deneme; dosya okuma, gerçek veri veya yayın işlemi yok."""
from collections import Counter
import re
from scripts import pilot_adaptor as a

KINDS = ("gezi", "lezzet", "akaryakit", "sarj")

def candidate(item):
    if not isinstance(item, dict):
        return None
    kind, row = item.get("kind"), item.get("row")
    if kind not in KINDS or not isinstance(row, dict):
        return None
    sid = row.get("id") if kind in ("gezi", "lezzet") else item.get("fixture_id")
    if isinstance(sid, str) and re.fullmatch(r"demo-[A-Za-z0-9._-]{1,80}", sid):
        return kind + "-" + sid
    return None

def convert(item):
    if not isinstance(item, dict):
        raise ValueError("entry_type")
    kind, row = item.get("kind"), item.get("row")
    if kind == "gezi":
        return a.gezi(row)
    if kind == "lezzet":
        return a.lezzet(item.get("document"), row)
    if kind in ("akaryakit", "sarj"):
        return a.istasyon(row, kind, item.get("fixture_id"))
    raise ValueError("entry_kind")

def process(items):
    if not isinstance(items, (list, tuple)):
        raise ValueError("batch_type")
    keys = [candidate(item) for item in items]
    counts = Counter(key for key in keys if key is not None)
    accepted, rejected = [], []
    for index, (item, key) in enumerate(zip(items, keys)):
        errors = []
        try:
            record = convert(item)
        except ValueError as exc:
            errors.extend(str(exc).split(","))
        if key is not None and counts[key] > 1:
            errors.append("duplicate_id")
        if errors:
            rejected.append({"index": index, "errors": errors})
        else:
            accepted.append(record)
    return {"synthetic": True, "total": len(items), "accepted": accepted,
            "rejected": rejected, "error_counts": dict(sorted(Counter(
                e for row in rejected for e in row["errors"]).items()))}
