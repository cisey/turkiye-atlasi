"""Measured synthetic lifecycle scale; no network, publication or file artifacts."""
import json
import resource
import time
from scripts import scale_preview as v3
from scripts.place_registry import PlaceRegistry
from lifecycle_contract import assemble, verify


def measure(count, skew):
    started = time.perf_counter()
    records = list(v3.generate(count, skew=skew))
    index, payload = v3.assemble(records)
    registry = PlaceRegistry()
    for row in records:
        registry.apply(dict(op="create", id=row["id"], kind=row["type"], evidence="demo-create"))
    del records
    # Distinct old IDs, half in a long chain to an active target, half retired.
    target = "synthetic:place:" + f"{1:032x}"
    for n in range(count+1, 2*count+1):
        registry.apply(dict(op="create", id=f"synthetic:place:{n:032x}", kind="gezi", evidence="demo-create-old"))
    for n in range(count+1, count+count//2+1):
        pid = f"synthetic:place:{n:032x}"
        next_id = f"synthetic:place:{n+1:032x}" if n < count+count//2 else target
        registry.apply(dict(op="redirect", id=pid, target=next_id, evidence="demo-merge"))
    for n in range(count+count//2+1, 2*count+1):
        registry.apply(dict(op="tombstone", id=f"synthetic:place:{n:032x}", evidence="demo-retire"))
    ledger = registry.export()
    del registry
    setup_seconds = time.perf_counter()-started
    started = time.perf_counter()
    root, parts = assemble(ledger,index,payload)
    build_seconds = time.perf_counter()-started
    started = time.perf_counter()
    assert verify(root,parts,ledger,index,payload)==count
    verify_seconds = time.perf_counter()-started
    assert root["active_count"]==root["inactive_count"]==count
    first = f"synthetic:place:{count+1:032x}"
    last = f"synthetic:place:{2*count:032x}"
    def find(pid):
        d=root["buckets"][v3.bucket(pid)]
        directory=v3.decode(parts[d["path"]])
        page=next(p for p in directory["parts"] if p["first"]<=pid<=p["last"])
        entry=next(e for e in v3.decode(parts[page["path"]])["entries"] if e["id"]==pid)
        return entry, len(parts[d["path"]])+len(parts[page["path"]])
    redirect, redirect_bytes=find(first)
    retired, retired_bytes=find(last)
    assert redirect["target_id"]==target and redirect["target_status"]=="active"
    assert retired["status"]=="tombstone"
    return dict(active=count,inactive=count,redirect_chain_length=count//2,skew=skew,
                root_bytes=len(v3.encode(root)),max_part_bytes=max(map(len,parts.values())),
                sidecar_bytes=len(v3.encode(root))+sum(map(len,parts.values())),
                sidecar_files=len(parts),data_bytes=len(v3.encode(index))+sum(map(len,payload.values())),
                redirect_sidecar_lookup_bytes=redirect_bytes,tombstone_sidecar_lookup_bytes=retired_bytes,
                setup_seconds=round(setup_seconds,3),build_seconds=round(build_seconds,3),
                verify_seconds=round(verify_seconds,3),peak_rss_kib_linux=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                release=root["release"],data_release=index["release"],published_records=0)

if __name__ == "__main__":
    for n,skew in ((10000,False),(200000,True)):
        print("LIFECYCLE_SCALE "+json.dumps(measure(n,skew),sort_keys=True),flush=True)
