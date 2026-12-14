import copy
import json
import unittest
from pathlib import Path
from scripts.publication_policy import load_policy, validate_policy, assess

REV="sha256:"+"a"*64
TODAY="2026-12-13"
def approval():
    return {"evidence_url":"https://example.invalid/permission","reviewer":"Sentetik inceleme",
            "reviewed_on":"2026-12-01","valid_until":"2026-12-31","license":"Sentetik",
            "obligations":["Sentetik atıf"],"scope":"static_publication"}
def policy():
    return {"version":1,"publication_enabled":False,"sources":{
        "demo":{"revision":REV,"reference":"https://example.invalid",
                "fields":{"name":{"status":"approved","reason":"Sentetik test","approval":approval()},
                          "lat":{"status":"pending","reason":"Sentetik bekliyor","approval":None},
                          "rating":{"status":"blocked","reason":"Sentetik engel","approval":None}}}}}
def dep(field="name",source="demo",revision=REV):
    return {"source":source,"revision":revision,"field":field}

class PublicationPolicyTests(unittest.TestCase):
    def check(self, lineage, doc=None, as_of=TODAY):
        return assess(policy() if doc is None else doc,lineage,as_of=as_of)

    def test_approved_declaration_never_enables_publication(self):
        r=self.check({"name":[dep()]})
        self.assertTrue(r["declared_permissions_pass"])
        self.assertEqual(r["declared_obligations"],["Sentetik atıf"])
        self.assertFalse(r["publication_approved"])
        self.assertFalse(r["provenance_verified"])
        self.assertTrue(r["publication_lock"])

    def test_global_lock_cannot_be_enabled(self):
        d=policy()
        d["publication_enabled"]=True
        with self.assertRaisesRegex(ValueError,"publication_locked"):
            validate_policy(d)

    def test_unknown_source_and_field(self):
        r=self.check({"name":[dep(source="unknown")],"lat":[dep("lon")]})
        self.assertEqual(r["denied_fields"],{"name":["unknown_source"],"lat":["unknown_field"]})

    def test_pending_and_blocked_fields(self):
        r=self.check({"lat":[dep("lat")],"rating":[dep("rating")]})
        self.assertEqual(r["denied_fields"],{"lat":["pending"],"rating":["blocked"]})

    def test_all_dependencies_must_pass(self):
        r=self.check({"name":[dep(),dep("rating")]})
        self.assertFalse(r["declared_permissions_pass"])
        self.assertEqual(r["denied_fields"]["name"],["blocked"])

    def test_revision_mismatch(self):
        r=self.check({"name":[dep(revision="sha256:"+"b"*64)]})
        self.assertEqual(r["denied_fields"]["name"],["unverified_revision"])

    def test_missing_revision(self):
        d=policy()
        d["sources"]["demo"]["revision"]=None
        d["sources"]["demo"]["fields"].pop("name")
        r=self.check({"lat":[dep("lat")]},d)
        self.assertEqual(r["denied_fields"]["lat"],["pending","unverified_revision"])

    def test_future_and_expired_approval(self):
        for today in ("2026-11-30","2027-01-01"):
            self.assertEqual(self.check({"name":[dep()]},as_of=today)["denied_fields"]["name"],["approval_outside_dates"])

    def test_bad_approval(self):
        for key,value in (("evidence_url","http://example.invalid"),("obligations",[]),("scope","anything"),("reviewed_on","2026-12-99")):
            d=policy()
            d["sources"]["demo"]["fields"]["name"]["approval"][key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):
                validate_policy(d)

    def test_empty_and_malformed_lineage(self):
        for lineage in ({},{"name":[]},{"name":[{}]},{"name":[dep(source=None)]},{"unknown":[dep()]}):
            with self.subTest(lineage=lineage),self.assertRaises(ValueError):
                self.check(lineage)

    def test_duplicate_json_keys(self):
        with self.assertRaisesRegex(ValueError,"duplicate_json_key"):
            load_policy(b'{"version":1,"version":1}')

    def test_checked_in_policy_is_locked_and_no_approved_fields(self):
        path=Path(__file__).resolve().parents[1]/"docs/contracts/publication-v1.json"
        d=load_policy(path.read_bytes())
        self.assertFalse(d["publication_enabled"])
        self.assertGreaterEqual(len(d["sources"]),13)
        for source,s in d["sources"].items():
            files=s["files"].items() if "files" in s else [(None,s)]
            for file_id,item in files:
                for field,r in item["fields"].items():
                    self.assertNotEqual(r["status"],"approved")
                    dependency=dep(field,source,item["revision"] or REV)
                    if file_id is not None:
                        dependency["file"]=file_id
                    result=self.check({"name":[dependency]},d)
                    self.assertNotIn("unknown_field",result["denied_fields"]["name"])
                    self.assertFalse(result["declared_permissions_pass"])
                    self.assertFalse(result["publication_approved"])

    def test_v16_pilot_policy_is_locked_and_approvals_are_pinned_cc0_only(self):
        path=Path(__file__).resolve().parents[1]/"docs/contracts/publication-v16-pilot.json"
        d=load_policy(path.read_bytes())
        self.assertFalse(d["publication_enabled"])
        self.assertEqual(set(d["sources"]),{"wikidata"})
        allowed={"raw.wikidata."+k for k in ("qid","label_tr","p31","p131","p625")}
        approved=set()
        for source,s in d["sources"].items():
            files=s["files"].items() if "files" in s else [(None,s)]
            for file_id,item in files:
                for field,r in item["fields"].items():
                    dependency=dep(field,source,item["revision"] or REV)
                    if file_id is not None:
                        dependency["file"]=file_id
                    result=self.check({"name":[dependency]},d,as_of="2026-12-14")
                    if r["status"]=="approved":
                        self.assertEqual(source,"wikidata")
                        self.assertIn(file_id,("q28197519","q6047922"))
                        self.assertIn(field,allowed)
                        self.assertEqual(r["approval"]["license"],"CC0-1.0")
                        self.assertTrue(result["declared_permissions_pass"])
                        approved.add((file_id,field))
                    else:
                        self.assertNotIn("unknown_field",result["denied_fields"]["name"])
                        self.assertFalse(result["declared_permissions_pass"])
                    self.assertFalse(result["publication_approved"])
                    self.assertFalse(result["provenance_verified"])
        self.assertEqual(approved,{(qid,field) for qid in ("q28197519","q6047922") for field in allowed})

    def test_raw_dependency_is_not_output_field(self):
        d=policy()
        d["sources"]["demo"]["fields"]["raw.city"]={"status":"pending","reason":"Sentetik","approval":None}
        r=self.check({"province_code":[dep("raw.city")]},d)
        self.assertEqual(r["denied_fields"]["province_code"],["pending"])
        with self.assertRaisesRegex(ValueError,"lineage_field"):
            self.check({"raw.city":[dep("raw.city")]},d)

    def multi_policy(self):
        d=policy()
        a=d["sources"]["demo"]
        b=copy.deepcopy(a)
        b["revision"]="sha256:"+"b"*64
        b["fields"]["name"]={"status":"pending","reason":"Bekliyor","approval":None}
        d["sources"]["demo"]={"reference":"https://example.invalid","files":{"first":a,"second":b}}
        return d

    def test_file_approval_does_not_transfer(self):
        d=self.multi_policy()
        first=dict(dep(),file="first")
        second=dict(dep(revision="sha256:"+"b"*64),file="second")
        self.assertTrue(self.check({"name":[first]},d)["declared_permissions_pass"])
        self.assertEqual(self.check({"name":[first,second]},d)["denied_fields"]["name"],["pending"])
        self.assertFalse(self.check({"name":[first]},d)["publication_approved"])

    def test_missing_unknown_or_wrong_file_digest(self):
        d=self.multi_policy()
        for item in (dep(),dict(dep(),file="unknown")):
            self.assertEqual(self.check({"name":[item]},d)["denied_fields"]["name"],["unknown_file"])
        self.assertEqual(self.check({"name":[dict(dep(revision="sha256:"+"b"*64),file="first")]},d)["denied_fields"]["name"],["unverified_revision"])
        self.assertEqual(self.check({"name":[dict(dep(),file="first")]} )["denied_fields"]["name"],["unknown_file"])

    def test_file_requires_pinned_digest(self):
        d=self.multi_policy()
        d["sources"]["demo"]["files"]["second"]["revision"]=None
        with self.assertRaisesRegex(ValueError,"source_revision"):
            validate_policy(d)
