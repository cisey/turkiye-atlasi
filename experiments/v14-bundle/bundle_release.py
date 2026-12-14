"""V14 local synthetic bundle. Never deploy or expose its private ledger.

One verified immutable snapshot contains active data, discovery, lifecycle,
ledger and an explicitly supplied shell. Only cooperating Linux writers.
No production signatures, hostile FS guarantee, or automatic retention GC.
"""
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile

from scripts import scale_preview as v3, scale_release as disk
import lifecycle_contract as lifecycle
import discovery_contract as discovery

FORMAT = "atlas-synthetic-bundle-v1"
POINTER = "atlas-synthetic-bundle-pointer-v1"
MAX_BUNDLE_BYTES = 512 * 1024 * 1024
MAX_BUNDLE_FILES = 10_000
MAX_STORE_BYTES = 768 * 1024 * 1024
MAX_STORE_FILES = 20_000
MAX_STORE_NODES = 50_000
MAX_LEDGER = 160 * 1024 * 1024
MAX_SHELL = 2 * 1024 * 1024
MAX_HISTORY = 128
SHELL_PATHS = {"discovery-demo.html", "discovery-demo.js", "scale-reader.js",
               "discovery-reader.js", "corridor.js", "lifecycle-reader.js",
               "favorite-review.html", "favorite-review.js", "bundle-demo.html", "bundle-demo.js"}


def require(ok, code):
    v3.require(ok, code)


def hex_id(value):
    return isinstance(value, str) and disk.RELEASE.fullmatch(value) is not None


def signed(doc):
    return dict(doc, release=v3.digest(v3.encode(doc)))


def budget(files):
    require(isinstance(files, dict) and len(files) <= MAX_BUNDLE_FILES,
            "bundle_file_budget")
    total = 0
    for path, raw in files.items():
        require(isinstance(path, str) and isinstance(raw, bytes), "bundle_file")
        total += len(raw)
        require(total <= MAX_BUNDLE_BYTES, "bundle_total_budget")
    return total


def build(ledger, index, payload, life, life_parts, search, search_parts, shell):
    require(isinstance(shell, dict) and bool(shell) and set(shell) <= SHELL_PATHS
            and all(isinstance(raw, bytes) for raw in shell.values()), "bundle_shell")
    require(sum(map(len, shell.values())) <= MAX_SHELL, "bundle_shell_budget")
    # Check aggregate size before expensive graph reconstruction.
    files = {}
    for base, root, parts in (("data", index, payload), ("lifecycle", life, life_parts),
                              ("discovery", search, search_parts)):
        require(isinstance(parts, dict) and all(isinstance(p, str) and isinstance(b, bytes)
                for p,b in parts.items()), "bundle_parts")
        require("index.json" not in parts, "bundle_index_collision")
        files[base+"/index.json"] = v3.encode(root)
        files.update({base+"/"+p:b for p,b in parts.items()})
    files.update({"shell/"+p:b for p,b in shell.items()})
    budget(files)
    raw_ledger = v3.encode(ledger)
    require(len(raw_ledger) <= MAX_LEDGER, "bundle_ledger_budget")
    files["ledger.json"] = raw_ledger
    budget(files)
    lifecycle.verify(life, life_parts, ledger, index, payload)
    discovery.verify(search, search_parts, index, payload)
    doc = signed(dict(format=FORMAT, synthetic=True, publication_approved=False,
                      published_records=0, data_release=index["release"],
                      lifecycle_release=life["release"], discovery_release=search["release"],
                      ledger_sha256=v3.digest(raw_ledger),
                      shell={p:v3.digest(b) for p,b in sorted(shell.items())},
                      active_count=index["count"], inactive_count=life["inactive_count"]))
    files["manifest.json"] = v3.encode(doc)
    budget(files)
    return doc, files


def validate(files, expected_release):
    require(hex_id(expected_release), "bundle_pin_required")
    budget(files)
    required = {"manifest.json", "ledger.json", "data/index.json",
                "lifecycle/index.json", "discovery/index.json"}
    require(required <= files.keys(), "bundle_missing")
    for path in required-{"ledger.json"}:
        require(len(files[path]) <= v3.MAX_ROOT, "bundle_root_budget")
    raw = files["ledger.json"]
    require(len(raw) <= MAX_LEDGER, "bundle_ledger_budget")
    try:
        ledger = json.loads(raw.decode("utf-8"))
        require(v3.encode(ledger) == raw, "bundle_ledger_encoding")
    except (UnicodeError, RecursionError, OverflowError) as exc:
        raise ValueError("bundle_ledger_encoding") from exc
    doc = v3.decode(files["manifest.json"])
    require(isinstance(doc,dict) and doc.get("release")==expected_release, "bundle_pin")
    def part(base):
        root = v3.decode(files[base+"/index.json"])
        parts = {p[len(base)+1:]:b for p,b in files.items()
                 if p.startswith(base+"/") and p != base+"/index.json"}
        return root, parts
    index,payload = part("data")
    life,life_parts = part("lifecycle")
    search,search_parts = part("discovery")
    shell = {p[6:]:b for p,b in files.items() if p.startswith("shell/")}
    expected, exact = build(ledger,index,payload,life,life_parts,search,search_parts,shell)
    require(doc==expected and files==exact, "bundle_mismatch")
    return doc, ledger


def root_path(root):
    root = Path(os.path.abspath(root))
    require(root.name=="scale-bundle-data", "bundle_output_directory")
    disk.safe_directory(root)
    disk.safe_directory(root/"releases")
    return root


def read_bundle(path, release):
    disk.safe_directory(path)
    require(path.is_dir() and hex_id(release), "bundle_directory")
    files, total, nodes = {}, 0, 0
    for node in path.rglob("*"):
        nodes += 1
        require(nodes<=MAX_STORE_NODES, "bundle_node_budget")
        info = node.lstat()
        if stat.S_ISDIR(info.st_mode):
            continue
        require(stat.S_ISREG(info.st_mode) and info.st_nlink==1, "bundle_file")
        rel = node.relative_to(path).as_posix()
        require(len(files)<MAX_BUNDLE_FILES, "bundle_file_budget")
        limit = MAX_LEDGER if rel=="ledger.json" else MAX_SHELL if rel.startswith("shell/") else v3.MAX_PART
        raw = disk.read_file(node,min(limit,max(0,MAX_BUNDLE_BYTES-total)))
        total += len(raw)
        require(total<=MAX_BUNDLE_BYTES, "bundle_total_budget")
        files[rel] = raw
    return validate(files,release)


def pointer(root):
    path=root/"index.json"
    if not path.exists() and not path.is_symlink():
        return None
    doc=v3.decode(disk.read_file(path,v3.MAX_ROOT))
    require(isinstance(doc,dict) and set(doc)=={"format","synthetic","publication_approved",
            "current","history","sequence","release"} and doc["format"]==POINTER
            and doc["synthetic"] is True and doc["publication_approved"] is False,
            "bundle_pointer")
    history=doc["history"]
    require(isinstance(history,list) and 1<=len(history)<=MAX_HISTORY
            and all(hex_id(x) for x in history) and len(history)==len(set(history))
            and doc["current"] in history and type(doc["sequence"]) is int
            and len(history)<=doc["sequence"]<=2**53-1
            and signed({k:v for k,v in doc.items() if k!="release"})==doc, "bundle_pointer")
    return doc


def expect(root, expected_pointer):
    old=pointer(root)
    require((old is None and expected_pointer is None) or
            (old is not None and hex_id(expected_pointer) and old["release"]==expected_pointer),
            "bundle_stale_pointer")
    return old


def next_pointer(old, current, history):
    doc=signed(dict(format=POINTER,synthetic=True,publication_approved=False,
                    current=current,history=history,sequence=1 if old is None else old["sequence"]+1))
    require(doc["sequence"]<=2**53-1 and len(history)<=MAX_HISTORY and
            len(v3.encode(doc))<=v3.MAX_ROOT, "bundle_history_budget")
    return doc


def store_budget(root, extra_bytes=0, extra_files=0, extra_nodes=0):
    # Count all retained bytes (including crash leftovers, lock and pointer).
    # The temporary new pointer also counts; no deletion to make space.
    total, count, nodes=extra_bytes, extra_files, extra_nodes
    for node in root.rglob("*"):
        nodes+=1
        require(nodes<=MAX_STORE_NODES, "bundle_store_nodes")
        info=node.lstat()
        if stat.S_ISDIR(info.st_mode):
            continue
        require(stat.S_ISREG(info.st_mode) and info.st_nlink==1, "bundle_store_file")
        total+=info.st_size
        count+=1
        require(total<=MAX_STORE_BYTES and count<=MAX_STORE_FILES, "bundle_store_budget")
    require(total<=MAX_STORE_BYTES and count<=MAX_STORE_FILES and
            nodes<=MAX_STORE_NODES, "bundle_store_budget")


def publish(root, files, *, expected_release, expected_pointer):
    doc,ledger=validate(files,expected_release)
    root=root_path(root)
    with disk.writer_lock(root):
        old=expect(root,expected_pointer)
        history=[] if old is None else old["history"]
        require(doc["release"] not in history,"bundle_rollback_required")
        if history:
            _,previous=read_bundle(root/"releases"/history[-1],history[-1])
            # A rollback does not reset the high-water ledger. New releases
            # must extend the latest accepted history, not the current view.
            events=previous["events"]
            require(ledger["version"]==previous["version"] and
                    ledger["synthetic"] is True and ledger["events"][:len(events)]==events,
                    "bundle_ledger_rewrite")
        updated=next_pointer(old,doc["release"],history+[doc["release"]])
        releases=root/"releases"
        dest=releases/doc["release"]
        exists=dest.exists() or dest.is_symlink()
        parent_dirs={str(parent) for path in files for parent in Path(path).parents if str(parent)!="."}
        store_budget(root,len(v3.encode(updated))+(0 if exists else budget(files)),
                     1+(0 if exists else len(files)),1+(0 if exists else len(files)+len(parent_dirs)+2))
        releases.mkdir(exist_ok=True)
        staging=None
        try:
            if not exists:
                staging=Path(tempfile.mkdtemp(prefix=".staging-",dir=releases))
                for path,raw in files.items():
                    target=staging/path
                    target.parent.mkdir(parents=True,exist_ok=True)
                    disk.write_file(target,raw)
                require(read_bundle(staging,doc["release"])[0]==doc,"bundle_stage")
                for node in sorted((p for p in staging.rglob("*") if p.is_dir()),
                                   key=lambda p:len(p.parts),reverse=True):
                    disk.sync_dir(node)
                disk.sync_dir(staging)
                os.rename(staging,dest)
                staging=None
                disk.sync_dir(releases)
            require(read_bundle(dest,doc["release"])[0]==doc,"bundle_candidate")
            store_budget(root,len(v3.encode(updated)),1,1)
            disk.switch(root,updated)
        finally:
            if staging is not None:
                shutil.rmtree(staging)
    return updated


def active(root, *, expected_pointer):
    root=root_path(root)
    old=expect(root,expected_pointer)
    require(old is not None,"bundle_no_active")
    doc,_=read_bundle(root/"releases"/old["current"],old["current"])
    return old,doc


def rollback(root, *, expected_pointer, expected_release):
    root=root_path(root)
    require(hex_id(expected_release),"bundle_pin_required")
    with disk.writer_lock(root):
        old=expect(root,expected_pointer)
        require(old is not None and expected_release in old["history"],"bundle_unknown_history")
        read_bundle(root/"releases"/expected_release,expected_release)
        updated=next_pointer(old,expected_release,old["history"])
        store_budget(root,len(v3.encode(updated)),1,1)
        disk.switch(root,updated)
    return updated
