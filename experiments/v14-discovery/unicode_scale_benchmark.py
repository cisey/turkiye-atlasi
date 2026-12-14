"""Adversarial 200k synthetic long-name test, without files or publication."""
import argparse
import json
import resource
import time
from scripts import scale_preview as v3
import discovery_contract as discovery


def rows(count, name):
    for row in v3.generate(count):
        yield dict(row, province_code="41", type="akaryakit", district_id="demo-41-1",
                   name=name, lat=40.123456789012344, lon=30.123456789012344)


def run(count, case):
    # 512 Unicode code points including the synthetic label. Hangul syllables
    # expand to three Jamo during NFD; emoji stress UTF-8 in the primary data.
    name = "Sentetik " + ("😀" if case == "utf8" else "각") * 503
    start = time.perf_counter()
    index, payload = v3.assemble(rows(count, name))
    build = time.perf_counter() - start
    start = time.perf_counter()
    assert v3.verify(index, payload) == count
    verified = time.perf_counter() - start
    root_raw = v3.encode(index)
    province = payload["provinces/41.json"]
    pages = v3.decode(province)["groups"][0]["pages"]
    first_bytes = len(root_raw) + len(province) + len(payload[pages[0]["path"]])
    assert first_bytes <= v3.MAX_FIRST_VIEW
    assert len(payload[pages[0]["path"]]) <= v3.MAX_FIRST_PAGE
    metrics = dict(case=case, records=count, name_codepoints=len(name),
                   name_utf8_bytes=len(name.encode()), root_bytes=len(root_raw),
                   province_directory_bytes=len(province), data_pages=len(pages),
                   first_page_bytes=len(payload[pages[0]["path"]]),
                   first_view_bytes=first_bytes, max_data_part_bytes=max(map(len,payload.values())),
                   data_total_bytes=len(root_raw)+sum(map(len,payload.values())),
                   build_seconds=round(build,3), verify_seconds=round(verified,3),
                   release=index["release"], published_records=0)
    print("UNICODE_DATA_SCALE "+json.dumps(metrics,sort_keys=True),flush=True)
    if case == "nfd":
        start = time.perf_counter()
        root, files = discovery.assemble(index,payload)
        side_build = time.perf_counter()-start
        key = discovery.name_key(name)
        assert len(key)==1509
        query,desc = discovery.name_plan(root,"각")
        directory = v3.decode(files[desc["path"]])
        assert "blocks" in directory, "expected actual oversized directory, not forced"
        selected = list(discovery.directory_pages(directory,files,query))
        assert sum(p["count"] for p in selected)==count
        assert all(len(raw)<=v3.MAX_PART for raw in files.values())
        start = time.perf_counter()
        assert discovery.verify(root,files,index,payload)==count
        print("UNICODE_DISCOVERY_SCALE "+json.dumps(dict(
            records=count, normalized_codepoints=len(key),normalized_utf8_bytes=len(key.encode()),
            root_bytes=len(v3.encode(root)),directory_bytes=len(files[desc["path"]]),
            blocks=len(directory["blocks"]),name_pages=len(selected),
            original_directory_bytes=len(v3.encode(dict(discovery.LOCK,mode="names",group=discovery.name_bucket(key),pages=selected))),
            max_part_bytes=max(map(len,files.values())),total_bytes=len(v3.encode(root))+sum(map(len,files.values())),
            build_seconds=round(side_build,3),verify_seconds=round(time.perf_counter()-start,3),
            peak_rss_kib_linux=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            release=root["release"],published_records=0),sort_keys=True),flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--case",choices=("utf8","nfd"),required=True)
    args=parser.parse_args()
    run(200000,args.case)
