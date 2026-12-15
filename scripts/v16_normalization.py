"""Isolated V16 normalization of two reviewed candidates. No live registry writes."""
import copy
import hashlib
import json
from pathlib import Path
from scripts.audit_district_reference import parse_candidate
from scripts.district_index import DistrictIndex
from scripts.publication_policy import assess, load_policy, unique
from scripts.source_ingestion import revision
from scripts.v16_pilot_bundle import build, encode, TARGETS, ADAPTER_REV

REFERENCE_REV = "sha256:2279fb7da51f15a87af051a58641e9f4e6f1afd738b59ff182cdba5d76e296de"
REFERENCE_URL = "https://cdn.tga.net.tr/tga-prod/document_pool/2026/5/18/il_ilce_kodlari.json"
NORMALIZER_REV = revision(Path(__file__).read_bytes())
# Reserved review identities, independent of label, coordinate, category and source revision.
# Never put these into the synthetic registry or automatically merge another source.
RESERVED = {
    "Q28197519": "pilot:place:cefa1e4a076b4b75898d8c4caa85bc25",
    "Q6047922": "pilot:place:b477912cf2c74c47ab9aecb5e9d9e750",
}
PROVINCES = {"41": "Kocaeli", "54": "Sakarya"}
REF_FIELDS = ("raw.il_kodu", "raw.il_adi", "raw.ilceler.ilce_kodu", "raw.ilceler.ilce_adi")


def pending(reason):
    return {"status": "pending", "reason": reason, "approval": None}


def normalize(raw_by_qid, policy_raw, reference_raw, *, as_of):
    if revision(reference_raw) != REFERENCE_REV:
        raise ValueError("v16_reference_revision")
    rows = parse_candidate(reference_raw)
    index = DistrictIndex(rows)
    bundle = build(raw_by_qid, policy_raw, as_of=as_of)
    policy = load_policy(policy_raw)
    # Extend only this review's permission context. The checked-in legacy and
    # CC0 policies are unchanged; no new permission is granted by this adapter.
    policy["sources"]["tga_district"] = {
        "reference": REFERENCE_URL, "revision": REFERENCE_REV,
        "fields": {f: pending("Resmi kapsam ve yeniden kullanım izni bekliyor.") for f in REF_FIELDS}}
    for source, rev in (("atlas_v16_adapter", ADAPTER_REV), ("atlas_v16_normalizer", NORMALIZER_REV)):
        policy["sources"][source] = {
            "reference": "https://github.com/cisey/turkiye-atlasi/blob/asama-1-mobil/docs/V16_PILOT_ENTRY.md",
            "revision": rev, "fields": {"rule.adapter": pending("Atlas dönüşüm kuralı; ayrı kabul gerekli.")}}
    if set(RESERVED) != set(TARGETS) or len(set(RESERVED.values())) != len(TARGETS):
        raise ValueError("pilot_identity_reservation")
    for c in bundle["candidates"]:
        r, lineage = c["record"], c["lineage"]
        qid = r["source_id"]
        _, district_qid, province, name = TARGETS[qid]
        resolved = index.resolve(PROVINCES[province], name, source="wikidata")
        if resolved["status"] != "exact" or resolved["province_code"] != province or c["district_source_id"] != district_qid:
            raise ValueError("v16_district_reference")
        normalizer = {"source": "atlas_v16_normalizer", "revision": NORMALIZER_REV, "field": "rule.adapter"}
        reference = [{"source": "tga_district", "revision": REFERENCE_REV, "field": f} for f in REF_FIELDS]
        r["id"] = RESERVED[qid]
        r["district_id"] = resolved["district_id"]
        r["district_name"] = resolved["district_name"]
        lineage["id"] = [*lineage["id"], normalizer]
        for key in ("province_code", "district_name", "district_id"):
            lineage[key] = [*lineage["province_code"][:2], *reference, normalizer]
        if set(r) != set(lineage):
            raise ValueError("v16_lineage_coverage")
        c["permission"] = assess(policy, lineage, as_of=as_of)
        # Access diagnostics must bind to the new reserved identity too.
        c["access"]["place_id"] = r["id"]
        c["normalization"] = {"district_reference_match": True, "category_rule_match": True,
                              "identity_reserved": True, "identity_registry_committed": False,
                              "reference_publication_approved": False}
    bundle["format"] = "atlas-v16-private-review-v2"
    bundle["normalizer_revision"] = NORMALIZER_REV
    bundle["district_reference_revision"] = REFERENCE_REV
    bundle["review_policy_revision"] = revision(encode(policy))
    return bundle


def summary(bundle):
    return {"format": bundle["format"], "bundle_sha256": hashlib.sha256(encode(bundle)).hexdigest(),
            "candidate_count": len(bundle["candidates"]), "published_records": 0, "publication_approved": False,
            "candidates": [{"source_id": c["record"]["source_id"], "field_count": len(c["record"]),
                            "lineage_count": len(c["lineage"]), "denied_fields": c["permission"]["denied_fields"],
                            **c["normalization"], "map_location_verified": False, "navigation_approved": False}
                           for c in bundle["candidates"]]}
