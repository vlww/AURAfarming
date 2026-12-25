"""Run with: python -m unittest discover tests"""
import json
import os
import sys
import tempfile
import unittest

os.environ["AURA_DATA_DIR"] = tempfile.mkdtemp()
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import plant_graph as pg
import scan_store

SOIL = {"moisture": 42.0, "salinity": 1.1, "ph": 6.5, "nitrogen": 60.0, "temperature": 19.0}


def disease(crop, condition, diagnosis=None):
    return {"crop": crop, "condition": condition, "diagnosis": diagnosis or condition.title(),
            "severity": "Moderate", "affected_pct": 14.0, "confidence": 91.0}


class PlantGraphTest(unittest.TestCase):
    def setUp(self):
        db = os.path.join(scan_store.DATA_DIR, "scans.db")
        if os.path.exists(db):
            os.remove(db)

    def scans(self):
        return [{**s, "created_at": "now"} for s in scan_store.list_scans()]

    def latest(self, soil=SOIL):
        return pg.graph_payload(self.scans(), soil)["scans"][0]

    def test_every_fact_is_valid_and_survives_the_build(self):
        ids = [n["id"] for n in pg.KNOWLEDGE["nodes"]]
        self.assertEqual(len(ids), len(set(ids)))
        for src, _, dst, source, claim in pg.KNOWLEDGE["edges"]:
            self.assertIn(src, ids)
            self.assertIn(dst, ids)
            self.assertIn(source, pg.KNOWLEDGE["sources"])
            self.assertTrue(claim)
        graph = pg.build_graph([])
        self.assertEqual(graph.number_of_nodes(), len(ids))
        self.assertEqual(graph.number_of_edges(), len(pg.KNOWLEDGE["edges"]))

    def test_same_name_resolves_by_crop(self):
        self.assertEqual(pg.match_finding("Apple Black Rot", "apple"), "apple_black_rot")
        self.assertEqual(pg.match_finding("Grape Black Rot", "grape"), "grape_black_rot")
        self.assertEqual(pg.match_finding("Peach Bacterial Spot", "peach"), "peach_bacterial_spot")
        self.assertEqual(pg.match_finding("Bell Pepper Bacterial Spot", "pepper"), "bacterial_spot")
        self.assertEqual(pg.match_finding("Corn (Maize) Northern Leaf Blight", "corn"), "nclb")

    def test_tomato_late_blight_warns_about_scanned_potato(self):
        scan_store.add_scan("disease", disease("Potato", "healthy", "Healthy"))
        scan_store.add_scan("disease", disease("Tomato", "Late Blight"))
        finding = self.latest()["findings"][0]
        self.assertEqual(finding["id"], "late_blight")
        self.assertEqual([(c["label"], c["seen"]) for c in finding["at_risk"]], [("Potato", True)])
        self.assertEqual(finding["reasons"][0]["status"], "match")
        wet = next(r for r in finding["reasons"] if r["text"].startswith("Wet leaves"))
        self.assertEqual(wet["status"], "check")

    def test_temperature_outside_range_is_not_a_match(self):
        scan_store.add_scan("disease", disease("Tomato", "Late Blight"))
        reasons = self.latest({**SOIL, "temperature": 32.0})["findings"][0]["reasons"]
        self.assertFalse([r for r in reasons if r["status"] == "match"])

    def test_healthy_labels(self):
        for crop, condition in (("Tomato", "healthy"), ("", "Healthy Tomato Plant")):
            scan_store.add_scan("disease", disease(crop, condition))
            scan = self.latest()
            self.assertTrue(scan["healthy"])
            self.assertEqual((scan["crop"], scan["findings"], scan["unknown"]), ("Tomato", [], []))

    def test_pests_known_and_unknown(self):
        scan_store.add_scan("pest", {"species_counts": {"Aphids": 3, "Rice Gall Midge": 1}, "total": 4, "risk": "Moderate"})
        scan = self.latest({**SOIL, "nitrogen": 90.0})
        self.assertEqual([f["id"] for f in scan["findings"]], ["aphid"])
        self.assertEqual(scan["unknown"], ["Rice Gall Midge"])
        self.assertEqual(scan["findings"][0]["reasons"][0]["status"], "match")

    def test_soil_links_are_marked_inferred(self):
        edges = pg.graph_payload([], {**SOIL, "nitrogen": 20.0})["edges"]
        soil = [e for e in edges if e["from"] == "soil_now"]
        self.assertEqual([(e["to"], e["confidence"]) for e in soil], [("low_nitrogen", "INFERRED")])

    def test_path(self):
        self.assertEqual(pg.find_path("leaf_wetness", "potato")["nodes"][0], "leaf_wetness")
        self.assertEqual(len(pg.find_path("whitefly", "tomato")["hops"]), 2)
        self.assertIsNone(pg.find_path("whitefly", "blueberry"))
        self.assertIsNone(pg.find_path("nope", "tomato"))

    def test_export_writes_graphify_file(self):
        scan_store.add_scan("disease", disease("Tomato", "Early Blight"))
        pg.refresh_export(scan_store.list_scans())
        with open(os.path.join(pg.DATA_DIR, "graphify-out", "graph.json"), encoding="utf-8") as f:
            self.assertIn("scan_1", {n["id"] for n in json.load(f)["nodes"]})


if __name__ == "__main__":
    unittest.main()
