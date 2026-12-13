"""Bounded EPDK response shape diagnostics. Never emit raw records or personal fields."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

MAX_BYTES=8*1024*1024
IDENTITY_FIELDS={"lisansNo","bayiLisansNo","sarjIstasyonuNo","sertifikaNo","markaAdi","il","ilce","enlem","boylam","latitude","longitude"}

def profile(raw):
    if not isinstance(raw,bytes) or not 0<len(raw)<=MAX_BYTES:
        raise ValueError("response_size")
    doc=json.loads(raw.decode("utf-8-sig"))
    shapes=Counter()
    arrays=Counter()
    fields=Counter()
    found=Counter()
    def visit(node,depth=0):
        if depth>12:
            raise ValueError("response_depth")
        if isinstance(node,dict):
            shapes["objects"]+=1
            # Never emit arbitrary keys; the only named counters are allowlisted.
            for k,v in node.items():
                if k in IDENTITY_FIELDS:
                    fields[k]+=1
                    if isinstance(v,(str,int,float)) and not isinstance(v,bool) and str(v).strip():
                        found[k]+=1
                visit(v,depth+1)
        elif isinstance(node,list):
            shapes["arrays"]+=1
            arrays[str(depth)]+=len(node)
            for v in node:
                visit(v,depth+1)
    visit(doc)
    return {"root_type":type(doc).__name__,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
            "shape_counts":dict(shapes),"array_items_by_depth":dict(arrays),
            "identity_field_counts":dict(fields),"nonblank_identity_fields":dict(found),
            "identity_semantics_verified":False,"publication_approved":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("file",type=Path)
    a=p.parse_args()
    with a.file.open("rb") as f:
        raw=f.read(MAX_BYTES+1)
    print(json.dumps(profile(raw),sort_keys=True))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
