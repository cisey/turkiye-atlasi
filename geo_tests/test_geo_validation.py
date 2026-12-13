import unittest
from scripts.geo_validation import BoundaryIndex, polygon, validate_location

def box(x0,y0,x1,y1):
    return {"type":"Polygon","coordinates":[[[x0,y0],[x1,y0],[x1,y1],[x0,y1],[x0,y0]]]}

def row(sid, geom, parent=None):
    return {"id":sid,"geometry":geom,"parent_id":parent}

class GeometryTests(unittest.TestCase):
    def setUp(self):
        self.p = BoundaryIndex([row("p1",box(29,40,31,42)),row("p2",box(31,40,33,42))])
        self.d = BoundaryIndex([row("d1",box(29,40,30,42),"p1"),row("d2",box(30,40,31,42),"p1"),row("d3",box(31,40,33,42),"p2")])

    def check(self, lat, lon, p="p1", d="d1"):
        return validate_location(self.p,self.d,lat,lon,p,d)

    def test_inside_lon_lat_order(self):
        r=self.check(41,29.5)
        self.assertEqual(r["status"],"spatial_match")
        self.assertFalse(r["publication_approved"])

    def test_wrong_district(self):
        self.assertEqual(self.check(41,30.5)["status"],"district_mismatch")

    def test_wrong_province(self):
        self.assertEqual(self.check(41,32)["status"],"province_mismatch")

    def test_missing_district(self):
        self.assertEqual(self.check(41,29.5,d=None)["status"],"district_missing")

    def test_shared_border_ambiguous(self):
        self.assertEqual(self.check(41,30)["status"],"district_ambiguous")
        self.assertEqual(self.check(41,31)["status"],"province_ambiguous")

    def test_outer_boundary_and_outside(self):
        self.assertEqual(self.check(41,29)["status"],"province_on_boundary")
        self.assertEqual(self.check(39,29)["status"],"province_outside")

    def test_invalid_coordinate(self):
        for v in (None,True,"41",float("nan"),float("inf"),10**400):
            self.assertEqual(self.check(v,29.5)["status"],"province_invalid_coordinate")

    def test_overlap_not_first_match(self):
        idx=BoundaryIndex([row("a",box(29,40,31,42)),row("b",box(30,40,32,42))])
        self.assertEqual(idx.locate(41,30.5)["status"],"ambiguous")

    def test_hole(self):
        geom=box(29,40,32,43)
        geom["coordinates"].append(box(30,41,31,42)["coordinates"][0])
        idx=BoundaryIndex([row("a",geom)])
        self.assertEqual(idx.locate(41.5,30.5)["status"],"outside")
        self.assertEqual(idx.locate(41.5,30)["status"],"on_boundary")

    def test_multipolygon_island(self):
        geom={"type":"MultiPolygon","coordinates":[box(29,40,30,41)["coordinates"],box(32,40,33,41)["coordinates"]]}
        idx=BoundaryIndex([row("a",geom)])
        self.assertEqual(idx.locate(40.5,32.5)["id"],"a")
        self.assertEqual(idx.locate(40.5,31)["status"],"outside")

    def test_unverified_parent(self):
        idx=BoundaryIndex([row("d1",box(29,40,30,42),None)])
        self.assertEqual(validate_location(self.p,idx,41,29.5,"p1","d1")["status"],"district_parent_unverified")

    def test_bad_geometry(self):
        invalid=[{"type":"Point","coordinates":[30,41]},
                 {"type":"Polygon","coordinates":[[[29,40],[31,42],[31,40],[29,42],[29,40]]]},
                 {"type":"Polygon","coordinates":[[[29,40],[30,40],[30,41],[29,41]]]},
                 {"type":"Polygon","coordinates":[[[29,40],[30,40],[30,91],[29,40]]]}]
        for geom in invalid:
            with self.assertRaises(ValueError):
                polygon(geom)

    def test_duplicate_or_empty_index(self):
        with self.assertRaises(ValueError):
            BoundaryIndex([])
        with self.assertRaises(ValueError):
            BoundaryIndex([row("a",box(29,40,30,41)),row("a",box(30,40,31,41))])
