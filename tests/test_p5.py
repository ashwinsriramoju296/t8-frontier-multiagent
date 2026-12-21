import unittest
from pathlib import Path

from p5_firms_water.risk import (load, parse, haversine_km, catchment_risk,
                                 DEFAULT_RADIUS_KM)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "firms_eu.csv"


class TestFirmsWater(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load(str(DATA))
        cls.hs = parse(cls.rows)

    def test_hotspots_loaded(self):
        self.assertEqual(len(self.rows), 32)
        self.assertEqual(len(self.hs), 32)

    def test_haversine_zero(self):
        self.assertAlmostEqual(haversine_km(45.0, 10.0, 45.0, 10.0), 0.0, places=6)

    def test_catchment_risk_contract(self):
        r = catchment_risk(self.rows)
        self.assertEqual(r["hotspots_total"], 32)
        self.assertIn(r["risk_level"], ("LOW", "MEDIUM", "HIGH"))
        self.assertGreaterEqual(r["hotspots_nearby"], 0)

    def test_radius_filter(self):
        r = catchment_risk(self.rows, radius_km=1.0)
        # very small radius -> no nearby
        self.assertEqual(r["hotspots_nearby"], 0)

    def test_deterministic(self):
        r1 = catchment_risk(self.rows)
        r2 = catchment_risk(self.rows)
        self.assertEqual(r1["hotspots_nearby"], r2["hotspots_nearby"])


if __name__ == "__main__":
    unittest.main()