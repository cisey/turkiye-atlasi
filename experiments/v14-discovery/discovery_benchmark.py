"""Synthetic scale measurements for discovery indexes; no service or publishing."""
import json
import time
import resource
from scripts import scale_preview as v3
from discovery_contract import assemble, verify, name_plan, candidate_name_pages, bbox_plan


def measure(count, skew):
    rows = v3.generate(count, skew=skew)
    if not skew:
        rows = (dict(row, lat=35+(i%81)/10, lon=25+((i*17)%211)/10)
                for i,row in enumerate(rows))
    index,payload = v3.assemble(rows)
    start = time.perf_counter()
    root,files = assemble(index,payload)
    build = time.perf_counter()-start
    start = time.perf_counter()
    assert verify(root,files,index,payload)==count
    verified = time.perf_counter()-start
    key,desc = name_plan(root,"Ölçek "+str(count))
    directory = v3.decode(files[desc["path"]])
    pages = candidate_name_pages(directory,key)
    matches = [e for p in pages for e in v3.decode(files[p["path"]])["entries"]
               if e["key"].startswith(key)]
    assert len(matches)==1 and matches[0]["id"] == f"synthetic:place:{count:032x}"
    broad,broad_desc = name_plan(root,"ölçek")
    broad_pages = candidate_name_pages(v3.decode(files[broad_desc["path"]]),broad)
    bbox = bbox_plan(root,39.99,29.99,40.01,30.01)
    spatial_pages = [p for d in bbox for p in v3.decode(files[d["path"]])["pages"]]
    matched = sum(39.99<=e["lat"]<=40.01 and 29.99<=e["lon"]<=30.01
                  for p in spatial_pages for e in v3.decode(files[p["path"]])["entries"])
    if skew:
        assert matched == count
    return dict(records=count,skew=skew,release=root["release"],data_release=index["release"],
                root_bytes=len(v3.encode(root)),part_files=len(files),max_part_bytes=max(map(len,files.values())),
                index_bytes=len(v3.encode(root))+sum(map(len,files.values())),
                build_seconds=round(build,3),verify_seconds=round(verified,3),
                precise_name_candidate_pages=len(pages),
                precise_name_candidate_bytes=len(files[desc["path"]])+sum(len(files[p["path"]]) for p in pages),
                broad_name_candidate_pages=len(broad_pages),bbox_candidate_cells=len(bbox),
                bbox_candidate_pages=len(spatial_pages),bbox_matches=matched,
                peak_rss_kib_linux=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,published_records=0)


if __name__ == "__main__":
    for count,skew in ((10000,False),(200000,True)):
        print("DISCOVERY_SCALE "+json.dumps(measure(count,skew),sort_keys=True),flush=True)
