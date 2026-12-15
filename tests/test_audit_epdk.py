import json
import unittest
from scripts.audit_epdk import profile,MAX_BYTES

class EpdkProfileTests(unittest.TestCase):
    def test_fields_and_no_values(self):
        r=profile(json.dumps({"data":[{"sarjIstasyonuNo":"ABC123","lisansNo":"L123","vergiNo":"SECRET","person":"NAME"}]}).encode())
        self.assertEqual(r["identity_field_counts"]["sarjIstasyonuNo"],1)
        self.assertNotIn("SECRET",json.dumps(r))
        self.assertNotIn("NAME",json.dumps(r))
        self.assertNotIn("vergiNo",json.dumps(r))
        self.assertFalse(r["publication_approved"])
    def test_empty_and_oversize(self):
        for raw in (b"",b"x"*(MAX_BYTES+1)):
            with self.assertRaises(ValueError):
                profile(raw)
    def test_deep_input(self):
        with self.assertRaisesRegex(ValueError,"response_depth"):
            profile(("["*14+"0"+"]"*14).encode())
    def test_nonblank(self):
        r=profile(b'[{"lisansNo":null},{"lisansNo":" "},{"lisansNo":"x"}]')
        self.assertEqual(r["identity_field_counts"]["lisansNo"],3)
        self.assertEqual(r["nonblank_identity_fields"]["lisansNo"],1)
