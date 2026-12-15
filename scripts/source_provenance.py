"""V15 read-only source pin and field permission preflight; never releases data."""
import fnmatch
import hashlib
import json
import re
import subprocess
from pathlib import PurePosixPath

from scripts.publication_policy import assess, validate_policy, REVISION, unique, FIELDS, day
from scripts.source_ingestion import SOURCES, rows_for, MAX_BYTES, reject_constant

SHA = re.compile(r"[0-9a-f]{40}")
PATH = re.compile(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*\.json")


def git(root, *args):
    try:
        return subprocess.run(
            ["git", "--no-replace-objects", "-C", str(root), *args],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            timeout=30,
        ).stdout
    except (OSError, subprocess.SubprocessError) as exc:
        raise ValueError("git_object_unavailable") from exc


def read_pinned_blob(root, contract, dataset, path, digest):
    """Inspect a trusted local clone against externally reviewed pins.

    Neither the contract nor policy is authenticated here. The caller must
    protect both inputs. No worktree bytes, network, write, or publication.
    Returns verified bytes in memory and metadata; no publication authorization.
    """
    if dataset not in SOURCES or dataset not in contract["datasets"]:
        raise ValueError("unknown_dataset")
    spec = contract["datasets"][dataset]
    commit = spec["ref"]
    repo = spec["repo"]
    if not isinstance(commit, str) or not SHA.fullmatch(commit):
        raise ValueError("commit_pin_required")
    if (not isinstance(path, str) or not PATH.fullmatch(path)
            or any(p in (".", "..") for p in path.split("/"))
            or not fnmatch.fnmatchcase(path, spec["path"])
            or len(PurePosixPath(path).parts) != len(PurePosixPath(spec["path"]).parts)):
        raise ValueError("path_outside_contract")
    if not isinstance(digest, str) or not REVISION.fullmatch(digest):
        raise ValueError("digest_pin_required")
    if git(root, "rev-parse", "--verify", commit + "^{commit}").strip().decode("ascii") != commit:
        raise ValueError("commit_mismatch")
    entry = git(root, "ls-tree", "-z", commit, "--", path)
    match = re.fullmatch(rb"100(?:644|755) blob ([0-9a-f]{40})\t" + re.escape(path.encode("ascii")) + rb"\x00", entry)
    if not match:
        raise ValueError("regular_blob_required")
    blob = match.group(1).decode("ascii")
    size = int(git(root, "cat-file", "-s", blob))
    if not 0 < size <= MAX_BYTES:
        raise ValueError("snapshot_size")
    raw = git(root, "cat-file", "blob", blob)
    if len(raw) != size or "sha256:" + hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("snapshot_revision_mismatch")
    return raw, {"dataset": dataset, "commit": commit, "path": path, "blob": blob,
                 "revision": digest, "bytes": size, "repo": repo}


def policy_file_bound(policy, pin, file_id):
    validate_policy(policy)
    source_policy = policy["sources"].get(SOURCES[pin["dataset"]], {})
    item = source_policy.get("files", {}).get(file_id) if isinstance(file_id, str) else None
    reference = "https://github.com/" + pin["repo"] + "/blob/" + pin["commit"] + "/" + pin["path"]
    return bool(item and item["revision"] == pin["revision"] and item["reference"] == reference)


def inspect_pin(root, contract, dataset, path, digest, policy, file_id, fields, *, as_of):
    """Declared field subset preflight; never authenticates permission evidence."""
    raw, pin = read_pinned_blob(root, contract, dataset, path, digest)
    try:
        doc = json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                         parse_constant=reject_constant)
    except (UnicodeError, RecursionError) as exc:
        raise ValueError("snapshot_json") from exc
    _, rows = rows_for(dataset, doc)
    collections = {"I": len(doc["I"]), "ek": len(doc.get("ek", []))} if dataset == "lezzet" else {"rows": len(rows)}
    malformed = sum(not isinstance(row, dict) for row in rows)

    source = SOURCES[dataset]
    bound = policy_file_bound(policy, pin, file_id)
    if (not isinstance(fields, dict) or not fields or
            any(not isinstance(v, str) or not v.startswith("raw.") for v in fields.values())):
        raise ValueError("requested_raw_fields")
    day(as_of)
    if any(k not in FIELDS for k in fields):
        raise ValueError("requested_output_fields")
    if bound:
        result = assess(policy, {
            output: [{"source": source, "file": file_id, "revision": digest, "field": field}]
            for output, field in fields.items()
        }, as_of=as_of)
    else:
        result = {"declared_permissions_pass": False,
                  "denied_fields": {k: ["file_pin_not_bound"] for k in fields},
                  "declared_obligations": []}
    # No row values, IDs or arbitrary input keys in this summary.
    return {"dataset": dataset, "commit": pin["commit"], "path": path, "blob": pin["blob"],
            "revision": digest, "bytes": pin["bytes"], "source_collection_counts": collections,
            "total": len(rows), "malformed_rows": malformed,
            "file_bytes_match_pin": True, "permission_file_bound": bound,
            "declared_permissions_pass": result["declared_permissions_pass"],
            "denied_fields": result["denied_fields"],
            "declared_obligations": result["declared_obligations"],
            "complete_lineage_verified": False, "location_verified": False,
            "publication_approved": False, "publication_lock": True}
