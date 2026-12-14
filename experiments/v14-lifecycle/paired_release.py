"""Local Linux-only paired synthetic release store. Never publish this directory.

One atomic pointer selects immutable data + lifecycle + ledger snapshots.
No auto-pruning; old pinned readers must retain their referenced release.
Cooperating writers only; no hostile filesystem or power-loss guarantee.
"""
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile

from scripts import scale_preview as v3, scale_release as disk
import lifecycle_contract as lifecycle

FORMAT = "atlas-synthetic-pair-v1"
MAX_LEDGER = 160 * 1024 * 1024
MAX_BYTES = 512 * 1024 * 1024
MAX_FILES = 10_000


def root_path(root):
    root = Path(os.path.abspath(root))
    v3.require(root.name == "scale-pair-data", "pair_output_directory")
    disk.safe_directory(root)
    disk.safe_directory(root / "releases")
    return root


def manifest(index, sidecar, ledger_raw):
    doc = dict(format=FORMAT, synthetic=True, publication_approved=False,
               published_records=0, data_release=index["release"],
               lifecycle_release=sidecar["release"], ledger_sha256=v3.digest(ledger_raw),
               active_count=index["count"], inactive_count=sidecar["inactive_count"])
    doc["release"] = v3.digest(v3.encode(doc))
    return doc


def build(ledger, index, payload, sidecar, parts):
    lifecycle.verify(sidecar, parts, ledger, index, payload)
    ledger_raw = v3.encode(ledger)
    v3.require(len(ledger_raw) <= MAX_LEDGER, "pair_ledger_budget")
    doc = manifest(index, sidecar, ledger_raw)
    files = {"manifest.json": v3.encode(doc), "ledger.json": ledger_raw,
             "data/index.json": v3.encode(index), "lifecycle/index.json": v3.encode(sidecar)}
    files.update({"data/" + path: raw for path, raw in payload.items()})
    files.update({"lifecycle/" + path: raw for path, raw in parts.items()})
    v3.require(len(files) <= MAX_FILES and sum(map(len, files.values())) <= MAX_BYTES,
               "pair_total_budget")
    return doc, files


def read_pair(path, release):
    disk.safe_directory(path)
    v3.require(path.is_dir() and isinstance(release, str) and disk.RELEASE.fullmatch(release),
               "pair_release")
    files, total = {}, 0
    for node in path.rglob("*"):
        mode = node.lstat().st_mode
        v3.require(not stat.S_ISLNK(mode), "pair_symlink")
        if stat.S_ISDIR(mode):
            continue
        v3.require(stat.S_ISREG(mode), "pair_file")
        rel = node.relative_to(path).as_posix()
        limit = (MAX_LEDGER if rel == "ledger.json" else v3.MAX_ROOT if
                 rel in ("manifest.json", "data/index.json", "lifecycle/index.json") else v3.MAX_PART)
        v3.require(len(files) < MAX_FILES, "pair_file_count")
        raw = disk.read_file(node, min(limit, max(0, MAX_BYTES-total)))
        total += len(raw)
        v3.require(total <= MAX_BYTES, "pair_total_budget")
        files[rel] = raw
    required = {"manifest.json", "ledger.json", "data/index.json", "lifecycle/index.json"}
    v3.require(required <= files.keys(), "pair_missing_file")
    doc = v3.decode(files["manifest.json"])
    v3.require(isinstance(doc, dict) and doc.get("release") == release and
               doc.get("ledger_sha256") == v3.digest(files["ledger.json"]), "pair_manifest")
    index = v3.decode(files["data/index.json"])
    sidecar = v3.decode(files["lifecycle/index.json"])
    try:
        ledger = json.loads(files["ledger.json"].decode("utf-8"))
        v3.require(v3.encode(ledger) == files["ledger.json"], "pair_ledger_encoding")
    except (UnicodeError, RecursionError, OverflowError) as exc:
        raise ValueError("pair_ledger_encoding") from exc
    payload = {k[5:]: v for k,v in files.items() if k.startswith("data/") and k != "data/index.json"}
    parts = {k[10:]: v for k,v in files.items() if k.startswith("lifecycle/") and k != "lifecycle/index.json"}
    expected, expected_files = build(ledger, index, payload, sidecar, parts)
    v3.require(doc == expected and files == expected_files, "pair_content_mismatch")
    return doc


def active(root):
    root = root_path(root)
    pointer = v3.decode(disk.read_file(root / "index.json", v3.MAX_ROOT))
    v3.require(isinstance(pointer, dict) and isinstance(pointer.get("release"), str) and
               disk.RELEASE.fullmatch(pointer["release"]), "pair_pointer")
    doc = read_pair(root / "releases" / pointer["release"], pointer["release"])
    v3.require(doc == pointer, "pair_pointer_mismatch")
    return doc


def publish(root, ledger, index, payload, sidecar, parts):
    root = root_path(root)
    doc, files = build(ledger, index, payload, sidecar, parts)
    with disk.writer_lock(root):
        releases = root / "releases"
        releases.mkdir(exist_ok=True)
        v3.require(not (root / "index.json").is_symlink(), "pair_symlink")
        dest = releases / doc["release"]
        staging = None
        try:
            if not dest.exists() and not dest.is_symlink():
                staging = Path(tempfile.mkdtemp(prefix=".staging-", dir=releases))
                for path, raw in files.items():
                    target = staging / path
                    target.parent.mkdir(parents=True, exist_ok=True)
                    disk.write_file(target, raw)
                v3.require(read_pair(staging, doc["release"]) == doc, "pair_stage")
                for node in sorted((p for p in staging.rglob("*") if p.is_dir()),
                                   key=lambda p: len(p.parts), reverse=True):
                    disk.sync_dir(node)
                disk.sync_dir(staging)
                os.rename(staging, dest)
                staging = None
                disk.sync_dir(releases)
            v3.require(read_pair(dest, doc["release"]) == doc, "pair_candidate")
            disk.switch(root, doc)
        finally:
            if staging is not None:
                shutil.rmtree(staging)
    return doc


def restore(root, release):
    root = root_path(root)
    v3.require(isinstance(release, str) and disk.RELEASE.fullmatch(release), "pair_release")
    v3.require(root.is_dir(), "pair_directory")
    with disk.writer_lock(root):
        v3.require(not (root / "index.json").is_symlink(), "pair_symlink")
        doc = read_pair(root / "releases" / release, release)
        disk.switch(root, doc)
    return doc
