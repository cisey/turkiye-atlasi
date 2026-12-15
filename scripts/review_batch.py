"""Local aggregate-only review batch; never emits POI records or a publishable package."""
from collections import Counter
import json
import os
from pathlib import Path
import tempfile

from scripts.source_ingestion import review_snapshot, SOURCES
from scripts.publication_policy import validate_policy

MAX_SNAPSHOTS=100
MAX_ROWS=20000

def build_review(snapshots, reference, ref_rev, bindings, bindings_rev, policy, *, as_of, spatial=None):
    validate_policy(policy)
    if not isinstance(snapshots,(list,tuple)) or not 0<len(snapshots)<=MAX_SNAPSHOTS:
        raise ValueError("snapshot_batch")
    results=[]
    seen=set()
    total=0
    for spec in snapshots:
        if not isinstance(spec,dict) or set(spec)!={"dataset","path","revision"}:
            raise ValueError("snapshot_spec")
        dataset,rev=spec["dataset"],spec["revision"]
        if not isinstance(dataset,str) or dataset not in SOURCES or not isinstance(rev,str):
            raise ValueError("snapshot_spec")
        key=(dataset,rev)
        if key in seen:
            raise ValueError("duplicate_snapshot")
        seen.add(key)
        r=review_snapshot(dataset,spec["path"],rev,reference,ref_rev,bindings,bindings_rev,policy,as_of=as_of,spatial=spatial)
        total+=r["total"]
        if total>MAX_ROWS:
            raise ValueError("batch_row_limit")
        results.append(r)
    return _summarize_results(results, total)


def _summarize_results(results, total):
    counts=Counter(key for r in results for key in r["identity_keys"] if key is not None)
    duplicates={k for k,n in counts.items() if n>1}
    snapshots_out=[]
    overall=Counter()
    for r in results:
        candidates={c["row_origin"]["row_index"]:c for c in r["review_candidates"]}
        rejected={c["row_index"]:c["reason"] for c in r["rejected"]}
        stats=Counter()
        reasons=Counter()
        for i,key in enumerate(r["identity_keys"]):
            candidate=candidates.get(i)
            reason=rejected.get(i)
            if candidate is not None and candidate["record"]["id"]!=key:
                raise ValueError("identity_invariant")
            if (candidate is None)==(reason is None):
                raise ValueError("disposition_invariant")
            if key in duplicates:
                stats["duplicate_quarantine"]+=1
                if reason is not None:
                    reasons["duplicate_also_"+reason]+=1
            elif reason is not None:
                stats["rejected"]+=1
                reasons[reason]+=1
            else:
                stats["review_only"]+=1
                if not candidate["permission"]["declared_permissions_pass"]:
                    stats["permission_denied_review"]+=1
        entry={k:stats[k] for k in ("duplicate_quarantine","rejected","review_only","permission_denied_review")}
        if sum(entry[k] for k in ("duplicate_quarantine","rejected","review_only"))!=r["total"]:
            raise ValueError("count_invariant")
        overall.update(entry)
        snapshots_out.append({"dataset":r["dataset"],"revision":r["revision"],"total":r["total"],
                              **entry,"rejection_reasons":dict(sorted(reasons.items()))})
    return {"format":"atlas-review-summary-v1","total":total,"snapshot_count":len(results),
            "duplicate_identity_groups":len(duplicates),**dict(overall),
            "snapshots":snapshots_out,"publication_approved":False,"published_records":0}

def _atomic_write(path, report):
    path=Path(path)
    if path.name!="review-summary.json":
        raise ValueError("review_filename")
    data=(json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")
    tmp=None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent,prefix=".review-",suffix=".tmp",delete=False) as f:
            tmp=Path(f.name)
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp,path)
        tmp=None
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)

def write_review_batch(path,snapshots,reference,ref_rev,bindings,bindings_rev,policy,*,as_of,spatial=None):
    report=build_review(snapshots,reference,ref_rev,bindings,bindings_rev,policy,as_of=as_of,spatial=spatial)
    _atomic_write(path,report)
    return report
