import json
import unittest
from scripts.museum_location_review import footprint, distance_to_outline
def sample():
    return {"elements":[{"type":"node","id":i,"lat":lat,"lon":lon} for i,lat,lon in [(1,40.7,30.1),(2,40.7,30.101),(3,40.701,30.101),(4,40.701,30.1)]]+[{"type":"way","id":1157956158,"version":1,"nodes":[1,2,3,4,1],"tags":{"wikidata":"Q27890315","tourism":"museum","building":"yes"}}]}
class OutlineReviewTests(unittest.TestCase):
    def test_inside_and_outside(self):
        g,v=footprint(json.dumps(sample()).encode(),"Q27890315")
        self.assertEqual(v,1)
        self.assertEqual(distance_to_outline(g,[40.7005,30.1005]),{"inside_or_boundary":True,"distance_m":0.0})
        d=distance_to_outline(g,[40.702,30.1005])
        self.assertFalse(d["inside_or_boundary"])
        self.assertGreater(d["distance_m"],100)
    def test_wrong_qid(self):
        d=sample()
        d["elements"][-1]["tags"]["wikidata"]="Q1"
        with self.assertRaisesRegex(ValueError,"osm_way_tags"):
            footprint(json.dumps(d).encode(),"Q27890315")
    def test_open_ring_rejected(self):
        d=sample()
        d["elements"][-1]["nodes"].pop()
        with self.assertRaisesRegex(ValueError,"osm_way_ring"):
            footprint(json.dumps(d).encode(),"Q27890315")
    def test_missing_reference(self):
        g,v=footprint(json.dumps(sample()).encode(),"Q27890315")
        self.assertIsNone(distance_to_outline(g,None))
