"""Large local-only bundle acceptance, no upload or deployment."""
import json
from pathlib import Path
import resource
import tempfile
import time
from scripts import scale_preview as v3
from scripts.place_registry import PlaceRegistry
import lifecycle_contract as lifecycle
import discovery_contract as discovery
import bundle_release as bundle

def run():
    registry=PlaceRegistry()
    shell={name:(Path("experiments/v14-discovery")/name).read_bytes()
           for name in ("discovery-demo.html","discovery-demo.js","discovery-reader.js","corridor.js")}
    shell["scale-reader.js"]=Path("js/scale-reader.js").read_bytes()
    shell.update({name:(Path("experiments/v14-lifecycle")/name).read_bytes()
                  for name in ("lifecycle-reader.js","favorite-review.html","favorite-review.js")})
    def add(start,end):
        for i,row in enumerate(v3.generate(end,skew=True)):
            if i>=start:
                registry.apply(dict(op="create",id=row["id"],kind=row["type"],evidence="demo-create"))
    def build(count):
        start=time.perf_counter()
        index,payload=v3.assemble(v3.generate(count,skew=True))
        ledger=registry.export()
        life,lp=lifecycle.assemble(ledger,index,payload)
        search,sp=discovery.assemble(index,payload)
        doc,files=bundle.build(ledger,index,payload,life,lp,search,sp,shell)
        return doc,files,round(time.perf_counter()-start,3)
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)/"scale-bundle-data"
        add(0,10000)
        a,af,old_build=build(10000)
        pointer_a=bundle.publish(root,af,expected_release=a["release"],expected_pointer=None)
        del af
        add(10000,200000)
        for n in range(200001,400001):
            pid=f"synthetic:place:{n:032x}"
            registry.apply(dict(op="create",id=pid,kind="gezi",evidence="demo-create-old"))
            registry.apply(dict(op="tombstone",id=pid,evidence="demo-retire"))
        b,bf,build_s=build(200000)
        start=time.perf_counter()
        pointer_b=bundle.publish(root,bf,expected_release=b["release"],expected_pointer=pointer_a["release"])
        publish_s=time.perf_counter()-start
        assert b["active_count"]==200000 and b["inactive_count"]==200000
        start=time.perf_counter()
        assert bundle.active(root,expected_pointer=pointer_b["release"])[1]==b
        active_s=time.perf_counter()-start
        start=time.perf_counter()
        restored=bundle.rollback(root,expected_pointer=pointer_b["release"],expected_release=a["release"])
        assert bundle.active(root,expected_pointer=restored["release"])[1]==a
        assert restored["history"]==pointer_b["history"]
        print("BUNDLE SCALE "+json.dumps(dict(active=b["active_count"],inactive=b["inactive_count"],
            bundle_bytes=bundle.budget(bf),files=len(bf),store_bytes=sum(p.stat().st_size for p in root.rglob("*") if p.is_file()),
            build_seconds=build_s,publish_seconds=round(publish_s,3),active_seconds=round(active_s,3),
            rollback_seconds=round(time.perf_counter()-start,3),retained=len(restored["history"]),
            peak_rss_kib_linux=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            release=b["release"],published_records=0),sort_keys=True),flush=True)

if __name__=="__main__":
    run()
