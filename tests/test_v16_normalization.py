import unittest
from unittest.mock import patch
from test_v16_pilot_bundle import fixtures, pinned
from scripts.v16_pilot_bundle import encode
from scripts.v16_normalization import normalize, summary, RESERVED
from scripts.source_ingestion import revision

def reference():
    return encode([
        {"il_kodu":41,"il_adi":"Kocaeli","ilceler":[{"ilce_kodu":1001,"ilce_adi":"İzmit"}]},
        {"il_kodu":54,"il_adi":"Sakarya","ilceler":[{"ilce_kodu":1002,"ilce_adi":"Adapazarı"}]},
    ])

class NormalizationTests(unittest.TestCase):
    def test_reserved_identity_and_complete_lineage(self):
        raw,policy=pinned(*fixtures())
        ref=reference()
        with patch("scripts.v16_normalization.REFERENCE_REV",revision(ref)):
            bundle=normalize(raw,policy,ref,as_of="2026-12-14")
            self.assertEqual(summary(bundle),summary(normalize(raw,policy,ref,as_of="2026-12-14")))
        for c in bundle["candidates"]:
            r=c["record"]
            self.assertEqual(r["id"],RESERVED[r["source_id"]])
            self.assertEqual(c["access"]["place_id"],r["id"])
            self.assertEqual(len(r),11)
            self.assertEqual(set(r),set(c["lineage"]))
            self.assertEqual(set(c["permission"]["denied_fields"]),{"id","source","type","category","province_code","district_name","district_id"})
            self.assertIn("pending",c["permission"]["denied_fields"]["district_id"])
            self.assertFalse(c["normalization"]["identity_registry_committed"])
            self.assertFalse(c["publication_approved"])
        self.assertNotIn("Sentetik müze",str(summary(bundle)))
        self.assertNotIn("tga:1001",str(summary(bundle)))

    def test_reference_tamper_and_missing_district(self):
        raw,policy=pinned(*fixtures())
        ref=reference()
        with patch("scripts.v16_normalization.REFERENCE_REV",revision(ref)):
            with self.assertRaisesRegex(ValueError,"v16_reference_revision"):
                normalize(raw,policy,ref+b" ",as_of="2026-12-14")
        wrong=ref.replace("İzmit".encode(),"Başka".encode())
        with patch("scripts.v16_normalization.REFERENCE_REV",revision(wrong)):
            with self.assertRaisesRegex(ValueError,"v16_district_reference"):
                normalize(raw,policy,wrong,as_of="2026-12-14")
