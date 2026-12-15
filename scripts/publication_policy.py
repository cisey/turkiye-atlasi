"""Permission policy prototype. Never grants publication or authenticates provenance."""
from collections import Counter
from datetime import date
import argparse
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

TOKEN=re.compile(r"[a-z][a-z0-9_.-]{0,79}")
REVISION=re.compile(r"sha256:[0-9a-f]{64}")
FIELDS={"id","source","source_id","name","province_code","district_id","district_name",
        "lat","lon","type","category","brand","operator","status","rating","review_count",
        "place_id","maps_url","description","image_url","geometry",
        "access_lat","access_lon","access_mode","access_role",
        "muzekart","donem","donem_kaynagi","charge_kw","charge_type","station_features","source_commit","updated_at"}
# Dependencies may refer to raw input fields or explicit derivation rules. Outputs remain FIELDS.
DEPENDENCY_FIELDS=FIELDS | {"raw.id","raw.name","raw.city","raw.district","raw.lat","raw.lon",
    "raw.tur","raw.gizli","raw.onem","raw.n","raw.root.il","raw.c","raw.e","raw.b","raw.t",
    "raw.il","raw.ic","raw.m","raw.muzekart","raw.donem","raw.donem_kaynagi","raw.kw","raw.tip",
    "raw.root.guncelleme","raw.root.schema_version","raw.root.I","raw.root.ek","raw.f","raw.snapshot","raw.station_id","raw.dataset","raw.revision","raw.row_index",
    "raw.province_code","raw.province_name","raw.district_id","raw.district_name",
    "raw.il_kodu","raw.il_adi","raw.ilceler.ilce_kodu","raw.ilceler.ilce_adi",
    "raw.wikidata.qid","raw.wikidata.label_tr","raw.wikidata.p31","raw.wikidata.p131","raw.wikidata.p625",
    "rule.adapter","rule.source_commit","rule.updated_at"}
STATUSES={"pending","blocked","approved"}

def unique(pairs):
    result={}
    for k,v in pairs:
        if k in result:
            raise ValueError("duplicate_json_key")
        result[k]=v
    return result

def text(v):
    return isinstance(v,str) and bool(v.strip()) and v==v.strip() and len(v)<=1000

def url(v):
    if not text(v):
        return False
    try:
        u=urlsplit(v)
        return u.scheme=="https" and bool(u.hostname) and not u.username and not u.password
    except ValueError:
        return False

def day(v):
    if not isinstance(v,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",v):
        raise ValueError("review_date")
    return date.fromisoformat(v)

def load_policy(raw):
    if not isinstance(raw,bytes) or not 0<len(raw)<=256*1024:
        raise ValueError("policy_size")
    return validate_policy(json.loads(raw.decode("utf-8"),object_pairs_hook=unique))

def validate_policy(doc):
    if not isinstance(doc,dict) or set(doc)!={"version","publication_enabled","sources"}:
        raise ValueError("policy_shape")
    if type(doc["version"]) is not int or doc["version"]!=1 or doc["publication_enabled"] is not False:
        raise ValueError("publication_locked")
    if not isinstance(doc["sources"],dict) or not doc["sources"]:
        raise ValueError("sources_shape")
    for sid,s in doc["sources"].items():
        if not isinstance(sid,str) or not TOKEN.fullmatch(sid) or not isinstance(s,dict):
            raise ValueError("source_shape")
        keys=set(s)
        if keys=={"revision","reference","fields"}:
            validate_file(s)
        elif keys=={"reference","files"}:
            if not url(s["reference"]) or not isinstance(s["files"],dict) or not s["files"]:
                raise ValueError("source_files")
            for file_id,item in s["files"].items():
                if not isinstance(file_id,str) or not TOKEN.fullmatch(file_id):
                    raise ValueError("file_id")
                validate_file(item,pinned=True)
        else:
            raise ValueError("source_shape")
    return doc

def validate_file(s, *, pinned=False):
    if not isinstance(s,dict) or set(s)!={"revision","reference","fields"} or not url(s["reference"]):
        raise ValueError("source_shape")
    rev=s["revision"]
    if (pinned or rev is not None) and (not isinstance(rev,str) or not REVISION.fullmatch(rev)):
        raise ValueError("source_revision")
    if not isinstance(s["fields"],dict) or not s["fields"]:
        raise ValueError("fields_shape")
    for field,rule in s["fields"].items():
        if field not in DEPENDENCY_FIELDS or not isinstance(rule,dict) or set(rule)!={"status","reason","approval"}:
            raise ValueError("field_rule")
        status=rule["status"]
        if not isinstance(status,str) or status not in STATUSES or not text(rule["reason"]):
            raise ValueError("field_status")
        a=rule["approval"]
        if status!="approved":
            if a is not None:
                raise ValueError("unexpected_approval")
            continue
        if rev is None or not isinstance(a,dict) or set(a)!={"evidence_url","reviewer","reviewed_on","valid_until","license","obligations","scope"}:
            raise ValueError("approval_shape")
        if not url(a["evidence_url"]) or not text(a["reviewer"]) or not text(a["license"]) or a["scope"]!="static_publication":
            raise ValueError("approval_evidence")
        if not isinstance(a["obligations"],list) or not a["obligations"] or not all(text(x) for x in a["obligations"]):
            raise ValueError("approval_obligations")
        if day(a["reviewed_on"])>day(a["valid_until"]):
            raise ValueError("approval_dates")

def file_rules(source):
    return source["files"].values() if "files" in source else (source,)


def assess(policy, lineage, *, as_of):
    """Evaluate declared field lineage, not its truth; no output authorization.

    lineage maps each requested output field to nonempty dependency objects
    {source, revision, field}, plus file for multi-file sources. The future trusted adapter must provide lineage.
    """
    validate_policy(policy)
    today=day(as_of)
    if not isinstance(lineage,dict) or not lineage:
        raise ValueError("lineage_shape")
    denied={}
    obligations=set()
    for output,deps in lineage.items():
        if output not in FIELDS or not isinstance(deps,list) or not deps:
            raise ValueError("lineage_field")
        reasons=set()
        for dep in deps:
            if not isinstance(dep,dict) or set(dep) not in ({"source","revision","field"},{"source","revision","field","file"}) or not all(isinstance(dep[k],str) for k in dep):
                raise ValueError("lineage_dependency")
            s=policy["sources"].get(dep["source"])
            if s is None:
                reasons.add("unknown_source")
                continue
            if "files" in s:
                if "file" not in dep or dep["file"] not in s["files"]:
                    reasons.add("unknown_file")
                    continue
                s=s["files"][dep["file"]]
            elif "file" in dep:
                reasons.add("unknown_file")
                continue
            if s["revision"] is None or dep["revision"]!=s["revision"]:
                reasons.add("unverified_revision")
            rule=s["fields"].get(dep["field"])
            if rule is None:
                reasons.add("unknown_field")
            elif rule["status"]!="approved":
                reasons.add(rule["status"])
            else:
                a=rule["approval"]
                if not day(a["reviewed_on"])<=today<=day(a["valid_until"]):
                    reasons.add("approval_outside_dates")
                obligations.update(a["obligations"])
        if reasons:
            denied[output]=sorted(reasons)
    return {"declared_permissions_pass":not denied,"denied_fields":denied,
            "declared_obligations":sorted(obligations),"provenance_verified":False,
            "publication_approved":False,"publication_lock":True}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("policy",type=Path)
    a=p.parse_args()
    with a.policy.open("rb") as f:
        policy=load_policy(f.read(256*1024+1))
    counts=Counter(r["status"] for s in policy["sources"].values() for item in file_rules(s) for r in item["fields"].values())
    print(json.dumps({"sources":len(policy["sources"]),"field_rules":dict(counts),
                      "publication_approved":False,"publication_lock":True},sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
