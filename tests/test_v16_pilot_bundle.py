import copy
import json
import unittest
from pathlib import Path
from scripts.v16_pilot_bundle import TARGETS, build, report, encode
from scripts.source_ingestion import revision

def fixtures():
    policy = json.loads((Path(__file__).resolve().parents[1]/"docs/contracts/publication-v16-pilot.json").read_bytes())
    docs = {}
    for q, (rev, district, _, _) in TARGETS.items():
        def claim(prop, value):
            return {"rank":"normal","mainsnak":{"property":prop,"snaktype":"value","datavalue":{"value":value}}}
        docs[q] = {"entities":{q:{"id":q,"type":"item","lastrevid":rev,
            "labels":{"tr":{"language":"tr","value":"Sentetik müze"}},
            "claims":{"P31":[claim("P31",{"id":"Q33506"})],"P131":[claim("P131",{"id":district})],
                      "P625":[claim("P625",{"latitude":40,"longitude":30,"globe":"http://www.wikidata.org/entity/Q2"})]}}}}
    return docs, policy

def pinned(docs, policy):
    raw = {q:encode(d) for q,d in docs.items()}
    for q,b in raw.items():
        policy["sources"]["wikidata"]["files"][q.lower()]["revision"] = revision(b)
    return raw, encode(policy)

class PilotBundleTests(unittest.TestCase):
    def test_lineage_lock_and_metadata_only(self):
        raw, policy = pinned(*fixtures())
        bundle = build(raw,policy,as_of="2026-12-14")
        summary = report(bundle)
        self.assertEqual(summary["candidate_count"],2)
        self.assertEqual(summary["published_records"],0)
        self.assertEqual(report(build(raw,policy,as_of="2026-12-14")),summary)
        for c in bundle["candidates"]:
            self.assertEqual(set(c["record"]),set(c["lineage"]))
            self.assertEqual(set(c["permission"]["denied_fields"]),{"id","source","type","category","province_code","district_name"})
            self.assertFalse(c["publication_approved"])
            self.assertTrue(c["access"]["map_declared_permissions_pass"])
            self.assertEqual(c["access"]["modes"]["driving"]["status"],"entrance_unknown")
        self.assertNotIn("Sentetik müze",str(summary))
        self.assertNotIn("40.0",str(summary))

    def test_wrong_pin_and_partial_scope(self):
        raw,policy = pinned(*fixtures())
        q=next(iter(raw))
        altered=dict(raw); altered[q]+=b" "
        with self.assertRaisesRegex(ValueError,"pilot_pin_mismatch"):
            build(altered,policy,as_of="2026-12-14")
        del raw[q]
        with self.assertRaisesRegex(ValueError,"pilot_scope"):
            build(raw,policy,as_of="2026-12-14")

    def test_reject_wrong_class_or_district_even_with_matching_digest(self):
        for prop in ("P31","P131"):
            docs,policy=fixtures()
            q=next(iter(docs))
            docs[q]["entities"][q]["claims"][prop][0]["mainsnak"]["datavalue"]["value"]["id"]="Q1"
            with self.subTest(prop=prop),self.assertRaisesRegex(ValueError,"pilot_class_or_district"):
                build(*pinned(docs,policy),as_of="2026-12-14")
