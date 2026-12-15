"""Verified synthetic paired search/spatial fixture for reader tests."""
import sys
from pathlib import Path
from scripts import scale_preview as v3
from discovery_contract import assemble, verify
import discovery_contract as contract

def main(root, dense=False, segmented=False):
    if segmented:
        # Force the same fallback path on a small fixture with multiple blocks.
        contract.DIRECTORY_LIMIT = 512
        contract.DIRECTORY_BLOCK_PAGES = 2
    root=Path(root)
    if not root.is_dir() or any(p.is_symlink() for p in (root,*root.parents)):
        raise ValueError("fixture_directory")
    labels=("İzmit Çeşme","IZMIT Çeşme","İzmir Müze","Şarj İstasyonu","Iğdır Parkı",
            "Çanakkale Kale","İzmit Çeşme","😀 Bahçe")
    coordinates=((35,25),(36,26),(43,46),(35.999,25.999),(42.999,45.999),
                 (40.25,30.25),(35,25),(43,46))
    rows=[dict(row,name="Sentetik "+labels[i%8],lat=coordinates[i%8][0],lon=coordinates[i%8][1])
          for i,row in enumerate(v3.generate(2000))]
    if dense:
        rows=v3.generate(200_000,skew=True)
    index,payload=v3.assemble(rows)
    side,parts=assemble(index,payload)
    verify(side,parts,index,payload)
    for name,manifest,files in (("scale-preview-data",index,payload),("discovery-preview-data",side,parts)):
        base=root/name
        base.mkdir()
        for rel,raw in files.items():
            target=base/"releases"/manifest["release"]/rel
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(raw)
        (base/"index.json").write_bytes(v3.encode(manifest))
    print(v3.encode(dict(expectedRelease=side["release"],expectedDataRelease=index["release"])).decode(),end="")

if __name__=="__main__":
    main(sys.argv[1], dense='--dense' in sys.argv[2:], segmented='--segmented' in sys.argv[2:])
