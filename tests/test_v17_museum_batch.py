import unittest
from scripts.v17_museum_batch import select, review, encode, LIMIT


def entity(qid, kind="Q33506"):
    def claim(prop, value):
        return {"rank":"normal","mainsnak":{"property":prop,"snaktype":"value","datavalue":{"value":value}}}
    return {"id":qid,"type":"item","lastrevid":123,"labels":{"tr":{"language":"tr","value":"Sentetik müze"}},
            "claims":{"P31":[claim("P31",{"id":kind})],"P131":[claim("P131",{"id":"Q129649"})]}}


class MuseumBatchTests(unittest.TestCase):
    def test_discovery_limit_and_accounting(self):
        rows=[{"item":{"value":"http://www.wikidata.org/entity/Q"+str(900000+i)},
               "province":{"value":"http://www.wikidata.org/entity/Q83965"}} for i in range(40)]
        selected=select(encode({"results":{"bindings":rows}}))
        self.assertEqual(len(selected),LIMIT)
        q=next(iter(selected))
        raw=encode({"entities":{q:entity(q)}})
        report,cards=review(selected,raw)
        self.assertEqual(report["requested"],report["review_candidates"]+report["quarantine"])
        self.assertEqual(len(cards),1)
        self.assertIsNone(cards[0]["map_point_candidate"])
        self.assertEqual(report["published_records"],0)
        self.assertNotIn("Sentetik müze",str(report))

    def test_unknown_class_and_unexpected_entity(self):
        selected={"Q1":{"41"}}
        report,_=review(selected,encode({"entities":{"Q1":entity("Q1","Q2")}}))
        self.assertEqual(report["audit"][0]["reason"],"category_review_required")
        with self.assertRaisesRegex(ValueError,"entity_response_scope"):
            review(selected,encode({"entities":{"Q2":entity("Q2")}}))

    def test_pinned_and_local_review(self):
        from scripts.v17_museum_batch import pinned_selection, verify_pins, local_export
        from pathlib import Path
        from tempfile import TemporaryDirectory
        raw=encode({'entities':{'Q1':entity('Q1')}})
        report,cards=review({'Q1':{'41'}},raw)
        selected,pins=pinned_selection(encode(report))
        self.assertEqual(selected,{'Q1':{'41'}})
        verify_pins(raw,pins)
        changed=entity('Q1'); changed['lastrevid']=999
        with self.assertRaisesRegex(ValueError,'manifest_revision_or_hash_mismatch'):
            verify_pins(encode({'entities':{'Q1':changed}}),pins)
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/'review'
            local_export(path,raw,report,cards)
            self.assertEqual((path/'snapshot.json').read_bytes(),raw)
            self.assertIn('Sentetik müze',(path/'review.html').read_text(encoding='utf-8'))
            with self.assertRaises(FileExistsError):
                local_export(path,raw,report,cards)
