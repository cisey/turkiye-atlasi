import unittest,tempfile
from pathlib import Path
from collect_completed import inventory
class Test(unittest.TestCase):
 def test_latest_only(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);a=root/"old";b=root/"new";a.mkdir();b.mkdir();(a/"a_places.json").write_text("[]");(b/"b_places.json").write_text("[]")
   d=inventory({str(a):("İzmir","Merkez"),str(b):("İzmir","Merkez")},root,{("izmir","merkez")})
   self.assertEqual(d["ready_file_count"],1);self.assertIn("b_places.json",d["files"][0]["file"])
 def test_missing(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);a=root/"empty";a.mkdir()
   d=inventory({str(a):("İzmir","Merkez")},root,{("izmir","merkez")})
   self.assertEqual(d["ready_file_count"],0);self.assertEqual(d["missing_food_district_count"],1)
 def test_ambiguous(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);a=root/"duplicate";a.mkdir();(a/"a_places.json").write_text("[]");(a/"b_places.json").write_text("[]")
   d=inventory({str(a):("İzmir","Merkez")},root,{("izmir","merkez")})
   self.assertEqual(d["review_counts"]["missing_or_ambiguous_json"],1)
 def test_outside_scope(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);d=inventory({str(root):("İzmir","Merkez")},root,{("izmir","buca")})
   self.assertEqual(d["review_counts"]["outside_food_atlas_scope"],1)
 def test_outside_root(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t)/"target";root.mkdir();d=inventory({str(root.parent):("İzmir","Merkez")},root,{("izmir","merkez")})
   self.assertEqual(d["review_counts"]["source_outside_output_root"],1)
if __name__=="__main__":unittest.main()
