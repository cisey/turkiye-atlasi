"""Build an isolated static preview from one pinned checked-in synthetic fixture only.

No real-input CLI, no production writer, no publication approval.
An immutable release directory is completed before an atomic index switch.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
from scripts.source_ingestion import revision, prepare_reference, load_bindings, review_snapshot
from scripts.publication_policy import load_policy

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=ROOT/"tests/fixtures/preview-v2.json"
FIXTURE_BLOB="1c2338dcd52d07740b75e90333a03c0707e8fd21"
DATASETS=("gezi_main","gezi_other","lezzet","fuel","charge")
KINDS=("gezi","lezzet","akaryakit","sarj")
PROVINCES={"41":"Kocaeli","54":"Sakarya"}
FIELDS=("name","province_code","district_id","district_name","lat","lon","type","category",
        "brand","muzekart","donem","charge_kw","charge_type")
FORMAT="atlas-synthetic-preview-v1"

def encode(doc):
    return (json.dumps(doc,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode("utf-8")

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def fixture_bytes():
    raw=FIXTURE.read_bytes()
    digest=hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
    if digest!=FIXTURE_BLOB:
        raise ValueError("fixture_blob_mismatch")
    return raw

def collect():
    raw=fixture_bytes()
    doc=json.loads(raw.decode("utf-8"))
    policy_raw=(ROOT/"docs/contracts/publication-v1.json").read_bytes()
    policy=load_policy(policy_raw)
    with tempfile.TemporaryDirectory() as tmp:
        def write(key,value):
            p=Path(tmp)/(key+".json")
            data=encode(value)
            p.write_bytes(data)
            return p,revision(data)
        ref_path,ref_rev=write("reference",doc["reference"])
        ref=prepare_reference(ref_path,ref_rev)
        snapshots={k:write(k,doc[k]) for k in DATASETS}
        bindings=[]
        for dataset,kind,ids in (("fuel","akaryakit",["a"]),("charge","sarj",["b","c"])):
            for i,key in enumerate(ids):
                bindings.append({"dataset":dataset,"revision":snapshots[dataset][1],"row_index":i,
                                 "kind":kind,"station_id":"demo-station-"+key*32})
        bp,br=write("bindings",bindings)
        mapping=load_bindings(bp,br)
        results=[review_snapshot(k,*snapshots[k],ref,ref_rev,mapping,br,policy,as_of="2026-12-13") for k in DATASETS]
    return results,{"fixture":revision(raw),"policy":revision(policy_raw),"reference":ref_rev,
                    "bindings":br,"snapshots":{k:v[1] for k,v in snapshots.items()}}

def duplicate_quarantine(results):
    counts=Counter(k for result in results for k in result["identity_keys"] if k is not None)
    return {"groups":sum(n>1 for n in counts.values()),"rows":sum(n for n in counts.values() if n>1)}

def preview_records(results):
    # Quarantine every occurrence, including identities on rejected rows.
    counts=Counter(k for result in results for k in result["identity_keys"] if k is not None)
    rows=[]
    for result in results:
        for c in result["review_candidates"]:
            r=c["record"]
            i=c["row_origin"]["row_index"]
            if result["identity_keys"][i]!=r["id"]:
                raise ValueError("identity_invariant")
            if counts[r["id"]]!=1:
                continue
            if c["publication_approved"] is not False or c["permission"]["publication_approved"] is not False:
                raise ValueError("preview_lock")
            if not r["name"].startswith("Sentetik ") or r["province_code"] not in PROVINCES or r["type"] not in KINDS:
                raise ValueError("fixture_scope")
            # No original Google/CID identifiers, raw row, ratings, or source URL in output.
            out={key:r[key] for key in FIELDS if key in r}
            out["id"]="synthetic:"+r["type"]+":"+sha(r["id"].encode())[:24]
            out["synthetic"]=True
            out["publication_approved"]=False
            rows.append(out)
    if len({r["id"] for r in rows})!=len(rows):
        raise ValueError("preview_duplicate_id")
    return sorted(rows,key=lambda r:(r["province_code"],r["type"],r["id"]))

def assemble():
    results,revisions=collect()
    records=preview_records(results)
    grouped=defaultdict(list)
    for r in records:
        grouped[r["province_code"],r["type"]].append(r)
    payload={}
    provinces=[]
    for code,name in PROVINCES.items():
        categories=[]
        for kind in KINDS:
            rows=grouped[code,kind]
            if not rows:
                categories.append({"type":kind,"count":0,"path":None,"sha256":None,"ids":[]})
                continue
            path=f"iller/{code}/{kind}.json"
            data=encode({"format":FORMAT,"province":code,"type":kind,"synthetic":True,
                         "publication_approved":False,"records":rows})
            payload[path]=data
            categories.append({"type":kind,"count":len(rows),"path":path,"sha256":sha(data),"ids":[r["id"] for r in rows]})
        provinces.append({"code":code,"name":name,"categories":categories})
    versions={"format":FORMAT,"synthetic":True,"publication_approved":False,"revisions":revisions}
    payload["veri-surumleri.json"]=encode(versions)
    # Release ID binds manifest metadata and every exact payload hash.
    manifest={"format":FORMAT,"synthetic":True,"publication_approved":False,
              "published_records":0,"count":len(records),"provinces":provinces,
              "quarantine":duplicate_quarantine(results),
              "versions":{"path":"veri-surumleri.json","sha256":sha(payload["veri-surumleri.json"])}}
    release=sha(encode(manifest))
    return dict(manifest,release=release),payload

def write_bytes(path,data):
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())

def verify_release(root,payload):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("release_directory")
    entries=list(root.rglob("*"))
    if any(p.is_symlink() for p in entries):
        raise ValueError("release_symlink")
    actual={p.relative_to(root).as_posix() for p in entries if p.is_file()}
    if actual!=set(payload) or any((root/k).read_bytes()!=v for k,v in payload.items()):
        raise ValueError("release_content_mismatch")

def build(root, *, identity_v2=False):
    root=Path(root)
    expected_name="identity-preview-data" if identity_v2 else "preview-data"
    if root.name!=expected_name or root.is_symlink():
        raise ValueError("preview_output_directory")
    if identity_v2:
        from scripts.identity_preview import assemble_identity_preview
        index,payload=assemble_identity_preview()
    else:
        index,payload=assemble()
    root.mkdir(parents=True,exist_ok=True)
    releases=root/"releases"
    if releases.is_symlink():
        raise ValueError("release_symlink")
    releases.mkdir(exist_ok=True)
    dest=releases/index["release"]
    staging=None
    temp_index=None
    try:
        if dest.exists() or dest.is_symlink():
            verify_release(dest,payload)
        else:
            staging=Path(tempfile.mkdtemp(prefix=".staging-",dir=releases))
            for path,data in payload.items():
                target=staging/path
                target.parent.mkdir(parents=True,exist_ok=True)
                write_bytes(target,data)
            verify_release(staging,payload)
            os.rename(staging,dest)
            staging=None
        # Readers of the previous index keep using the old immutable release.
        with tempfile.NamedTemporaryFile(dir=root,prefix=".index-",delete=False) as stream:
            temp_index=Path(stream.name)
            stream.write(encode(index))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_index,root/"index.json")
        temp_index=None
    finally:
        if staging is not None:
            shutil.rmtree(staging)
        if temp_index is not None:
            temp_index.unlink(missing_ok=True)
    return index

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path,help="preview-data (v1) or identity-preview-data (v2) directory")
    p.add_argument("--identity-v2", action="store_true", help="isolated V13 synthetic identity package")
    a=p.parse_args()
    report=build(a.output, identity_v2=a.identity_v2)
    print(json.dumps({"release":report["release"],"records":report["count"],
                      "packages":sum(x["count"]>0 for p in report["provinces"] for x in p["categories"]),
                      "synthetic":True,"published_records":0,"quarantine":report["quarantine"]},sort_keys=True))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
