"""Isolated V14 synthetic release store. Atomic pointer, no live deployment."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile

from scripts.scale_preview import assemble, generate, verify, encode, require, MAX_ROOT, MAX_PART

RELEASE = re.compile(r"[a-f0-9]{64}")


def safe_directory(path):
    # Do not follow a symlink in the output root or any ancestor.
    for node in [path, *path.parents]:
        require(not node.is_symlink(), "release_symlink")
    require(not path.exists() or path.is_dir(), "release_directory")


def read_file(path, limit):
    require(not path.is_symlink() and path.is_file(), "release_file")
    require(path.stat().st_size <= limit, "file_budget")
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    require(len(raw) <= limit, "file_budget")
    return raw


def read_release(path, release):
    safe_directory(path)
    require(path.is_dir() and RELEASE.fullmatch(release), "release_directory")
    raw = read_file(path / "manifest.json", MAX_ROOT)
    index = json.loads(raw)
    require(isinstance(index, dict) and index.get("release") == release and
            encode(index) == raw, "release_manifest")
    payload = {}
    for node in path.rglob("*"):
        mode = node.lstat().st_mode
        require(not stat.S_ISLNK(mode), "release_symlink")
        if stat.S_ISDIR(mode):
            continue
        require(stat.S_ISREG(mode), "release_file")
        relative = node.relative_to(path).as_posix()
        if relative != "manifest.json":
            payload[relative] = read_file(node, MAX_PART)
    verify(index, payload)
    return index, payload


def root_path(root):
    path = Path(os.path.abspath(root))
    require(path.name == "scale-preview-data", "scale_output_directory")
    safe_directory(path)
    safe_directory(path / "releases")
    return path


def sync_dir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def write_file(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def switch(root, index):
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(dir=root, prefix=".index-", delete=False) as stream:
            tmp = Path(stream.name)
            stream.write(encode(index))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, root / "index.json")
        tmp = None
        sync_dir(root)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def active(root):
    root = root_path(root)
    raw = read_file(root / "index.json", MAX_ROOT)
    index = json.loads(raw)
    require(isinstance(index, dict) and isinstance(index.get("release"), str)
            and RELEASE.fullmatch(index["release"]) and encode(index) == raw, "index_schema")
    verified, _ = read_release(root / "releases" / index["release"], index["release"])
    require(index == verified, "index_release_mismatch")
    return verified


def publish(root, index, payload):
    root = root_path(root)
    verify(index, payload)
    root.mkdir(parents=True, exist_ok=True)
    releases = root / "releases"
    releases.mkdir(exist_ok=True)
    require(not (root / "index.json").is_symlink(), "release_symlink")
    dest = releases / index["release"]
    staging = None
    try:
        if not dest.exists() and not dest.is_symlink():
            staging = Path(tempfile.mkdtemp(prefix=".staging-", dir=releases))
            for path, raw in payload.items():
                file = staging / path
                file.parent.mkdir(parents=True, exist_ok=True)
                write_file(file, raw)
            write_file(staging / "manifest.json", encode(index))
            read_release(staging, index["release"])
            for node in sorted((p for p in staging.rglob("*") if p.is_dir()),
                               key=lambda p: len(p.parts), reverse=True):
                sync_dir(node)
            sync_dir(staging)
            os.rename(staging, dest)
            staging = None
            sync_dir(releases)
        stored, stored_payload = read_release(dest, index["release"])
        require(stored == index and stored_payload == payload, "release_content_mismatch")
        switch(root, index)
    finally:
        if staging is not None:
            shutil.rmtree(staging)
    return index


def restore(root, release):
    root = root_path(root)
    require(isinstance(release, str) and RELEASE.fullmatch(release), "release_id")
    require(not (root / "index.json").is_symlink(), "release_symlink")
    index, _ = read_release(root / "releases" / release, release)
    switch(root, index)
    return index


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--count", type=int, choices=(10_000, 200_000), default=10_000)
    parser.add_argument("--skew", action="store_true")
    args = parser.parse_args()
    index = publish(args.output, *assemble(generate(args.count, skew=args.skew)))
    print(json.dumps({"release": index["release"], "records": index["count"],
                      "verified_active": active(args.output)["release"] == index["release"],
                      "synthetic": True, "published_records": 0}, sort_keys=True))


if __name__ == "__main__":
    main()
