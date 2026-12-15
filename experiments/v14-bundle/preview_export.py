"""Export an immutable, synthetic-only HTTP preview from a verified bundle.
Never copy the private ledger or local pointer/manifest. Temporary CI use only.
"""
from pathlib import Path
import tempfile
import shutil
import os
from scripts import scale_preview as v3, scale_release as disk
import bundle_release as bundle

REQUIRED = {"bundle-demo.html","bundle-demo.js","scale-reader.js",
            "discovery-reader.js","corridor.js","lifecycle-reader.js",
            "discovery-demo.html","discovery-demo.js"}


def project(files, expected_release):
    doc,_=bundle.validate(files,expected_release)
    shell={p[6:]:b for p,b in files.items() if p.startswith("shell/")}
    v3.require(REQUIRED<=shell.keys(),"preview_shell_missing")
    # Only allow the explicitly verified integrated shell. The old review
    # fixture has its own sample IDs; don't export it accidentally.
    result={p:shell[p] for p in sorted(REQUIRED)}
    for source,target,release_key in (
        ("data","scale-preview-data","data_release"),
        ("discovery","discovery-preview-data","discovery_release"),
        ("lifecycle","lifecycle-preview-data","lifecycle_release")):
        result[target+"/index.json"]=files[source+"/index.json"]
        for path,raw in files.items():
            if path.startswith(source+"/") and path!=source+"/index.json":
                result[target+"/releases/"+doc[release_key]+"/"+path[len(source)+1:]]=raw
    pins=dict(bundleRelease=doc["release"],expectedDataRelease=doc["data_release"],
              expectedDiscoveryRelease=doc["discovery_release"],expectedLifecycleRelease=doc["lifecycle_release"])
    result["trusted-fixture.js"]=(b"globalThis.ATLAS_BUNDLE_FIXTURE=Object.freeze("+v3.encode(pins).rstrip(b"\n")+
        b");\nglobalThis.ATLAS_DISCOVERY_FIXTURE=Object.freeze({expectedRelease:ATLAS_BUNDLE_FIXTURE.expectedDiscoveryRelease,expectedDataRelease:ATLAS_BUNDLE_FIXTURE.expectedDataRelease});\n")
    bundle.budget(result)
    return result


def export(root, files, expected_release):
    root=Path(os.path.abspath(root))
    disk.safe_directory(root)
    v3.require(root.name=="bundle-http-preview" and root.is_dir(),"preview_output_directory")
    projected=project(files,expected_release)
    dest=root/expected_release
    with disk.writer_lock(root):
        v3.require(not dest.exists() and not dest.is_symlink(),"preview_immutable")
        stage=Path(tempfile.mkdtemp(prefix=".preview-",dir=root))
        try:
            for path,raw in projected.items():
                target=stage/path
                target.parent.mkdir(parents=True,exist_ok=True)
                disk.write_file(target,raw)
            actual={p.relative_to(stage).as_posix():p.read_bytes() for p in stage.rglob("*") if p.is_file()}
            v3.require(actual==projected,"preview_content")
            os.rename(stage,dest)
        finally:
            if stage.exists():
                shutil.rmtree(stage)
    return dest
