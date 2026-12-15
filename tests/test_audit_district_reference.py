import json
import unittest
from scripts.audit_district_reference import audit, parse_candidate, MAX_BYTES

def fixture():
    return [{"il_kodu": 1, "il_adi": "Sentetik İl",
             "ilceler": [{"ilce_kodu": 1001, "ilce_adi": "MERKEZ"}]},
            {"il_kodu": 2, "il_adi": "Sentetik Diğer",
             "ilceler": [{"ilce_kodu": 1002, "ilce_adi": "MERKEZ"}]}]

def raw(value):
    return json.dumps(value, ensure_ascii=False).encode()

class ReferenceTests(unittest.TestCase):
    def test_codes_are_namespaced_and_padded(self):
        r = parse_candidate(raw(fixture()))[0]
        self.assertEqual(r["province_code"], "01")
        self.assertEqual(r["district_id"], "tga:1001")

    def test_partial_scope_never_approves(self):
        r = audit(raw(fixture()))
        self.assertEqual((r["provinces"], r["districts"], r["merkez"]), (2, 2, 2))
        self.assertFalse(r["expected_scope_match"])
        self.assertFalse(r["publication_approved"])
        self.assertFalse(r["independently_verified"])
        self.assertEqual(len(r["sha256"]), 64)

    def test_full_synthetic_scope_still_not_approved(self):
        data = []
        n = 1
        for p in range(1, 82):
            count = 13 if p == 1 else 12
            districts = []
            for j in range(count):
                districts.append({"ilce_kodu": n, "ilce_adi": "MERKEZ" if j == 0 and p <= 51 else f"Sentetik {j}"})
                n += 1
            data.append({"il_kodu": p, "il_adi": f"Sentetik {p}", "ilceler": districts})
        r = audit(raw(data))
        self.assertTrue(r["expected_scope_match"])
        self.assertFalse(r["publication_approved"])

    def test_duplicate_province(self):
        data = fixture()
        data[1]["il_kodu"] = 1
        with self.assertRaisesRegex(ValueError, "duplicate_province"):
            parse_candidate(raw(data))

    def test_duplicate_district_code(self):
        data = fixture()
        data[1]["ilceler"][0]["ilce_kodu"] = 1001
        with self.assertRaisesRegex(ValueError, "duplicate_district_id"):
            parse_candidate(raw(data))

    def test_duplicate_name_in_same_province(self):
        data = fixture()
        data[0]["ilceler"].append({"ilce_kodu": 1003, "ilce_adi": " merkez "})
        with self.assertRaisesRegex(ValueError, "duplicate_district_name"):
            parse_candidate(raw(data))

    def test_invalid_codes(self):
        for bad in (True, "1001", 0, 9999):
            data = fixture()
            data[0]["ilceler"][0]["ilce_kodu"] = bad
            with self.assertRaisesRegex(ValueError, "district_code"):
                parse_candidate(raw(data))

    def test_malformed_and_oversize(self):
        for data in (b"{}", b"[]", b"bad", b"\xff", b"x" * (MAX_BYTES + 1),
                     b'[{"il_kodu":1,"il_kodu":2}]'):
            with self.assertRaises(ValueError):
                parse_candidate(data)

    def test_schema_drift(self):
        data = fixture()
        data[0]["extra"] = 1
        with self.assertRaisesRegex(ValueError, "province_shape"):
            parse_candidate(raw(data))
