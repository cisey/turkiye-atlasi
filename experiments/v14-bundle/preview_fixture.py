"""Two successive verified synthetic releases for integrated HTTP tests."""
import sys
from pathlib import Path
from scripts import scale_preview as v3
from scripts.place_registry import PlaceRegistry
import lifecycle_contract as life
import discovery_contract as discovery
import bundle_release as bundle
import preview_export as preview


def make(root):
    root=Path(root)
    shell={}
    for name in sorted(preview.REQUIRED):
        base=Path("experiments/v14-bundle" if name.startswith("bundle-") else
                  "experiments/v14-lifecycle" if name=="lifecycle-reader.js" else
                  "js" if name=="scale-reader.js" else "experiments/v14-discovery")
        shell[name]=(base/name).read_bytes()
    rows=[dict(row,name=f"Sentetik İzmit {i+1}",lat=40.0+i/100,lon=30.0)
          for i,row in enumerate(v3.generate(8))]
    registry=PlaceRegistry()
    for r in rows:
        registry.apply(dict(op="create",id=r["id"],kind=r["type"],evidence="demo-create"))
    def build(rows):
        index,payload=v3.assemble(rows)
        ledger=registry.export()
        l,lp=life.assemble(ledger,index,payload)
        d,dp=discovery.assemble(index,payload)
        return bundle.build(ledger,index,payload,l,lp,d,dp,shell)
    a,af=build(rows)
    registry.apply(dict(op="redirect",id=rows[0]["id"],target=rows[2]["id"],evidence="demo-merge"))
    registry.apply(dict(op="tombstone",id=rows[1]["id"],evidence="demo-retire"))
    updated=[dict(r,name="Sentetik İzmit Güncel",lat=40.5,lon=30.5) if i==3 else r
             for i,r in enumerate(rows) if i not in (0,1)]
    b,bf=build(updated)
    # Separate private store outside the HTTP root; exports contain no ledger.
    private=root.parent.parent.parent/"scale-bundle-data"
    pa=bundle.publish(private,af,expected_release=a["release"],expected_pointer=None)
    pb=bundle.publish(private,bf,expected_release=b["release"],expected_pointer=pa["release"])
    assert bundle.active(private,expected_pointer=pb["release"])[1]==b
    preview.export(root,af,a["release"])
    preview.export(root,bf,b["release"])
    print(v3.encode(dict(a=a["release"],b=b["release"],ids=[r["id"] for r in rows])).decode(),end="")


if __name__=="__main__":
    make(sys.argv[1])
