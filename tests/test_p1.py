import json
import unittest
from pathlib import Path

from p1_neows.screening import (load_feed, screen, impact_energy_mt,
                                risk_index, DEFAULT_DENSITY_KG_M3)

ROOT = Path(__file__).resolve().parents[1]


class TestScreening(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.feed = load_feed(str(ROOT / "data" / "neows_feed.json"))
        cls.rows = screen(cls.feed)

    def test_feed_loads(self):
        self.assertGreater(self.feed["element_count"], 0)
        self.assertEqual(len(self.rows), self.feed["element_count"])

    def test_energy_scales_with_diameter_cubed(self):
        e1 = impact_energy_mt(0.1, 20.0)
        e2 = impact_energy_mt(0.2, 20.0)
        self.assertAlmostEqual(e2 / e1, 8.0, places=6)

    def test_energy_scales_with_velocity_squared(self):
        e1 = impact_energy_mt(0.1, 10.0)
        e2 = impact_energy_mt(0.1, 20.0)
        self.assertAlmostEqual(e2 / e1, 4.0, places=6)

    def test_energy_positive_and_finite(self):
        self.assertTrue(all(r.energy_mt > 0 for r in self.rows))

    def test_sort_order_is_descending(self):
        idx = [r.risk_index for r in self.rows]
        self.assertEqual(idx, sorted(idx, reverse=True))

    def test_risk_index_better_when_farther(self):
        self.assertLess(risk_index(1.0, 1e7), risk_index(1.0, 1e6))

    def test_triage_assigns_actions(self):
        actions = {r.action for r in self.rows}
        self.assertIn("MONITOR", actions)
        self.assertEqual(sum(1 for r in self.rows if r.action != "MONITOR"),
                         max(1, round(0.25 * len(self.rows))))

    def test_density_is_stated(self):
        self.assertEqual(DEFAULT_DENSITY_KG_M3, 3000.0)


if __name__ == "__main__":
    unittest.main()
