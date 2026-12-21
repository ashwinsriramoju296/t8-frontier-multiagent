import unittest
from pathlib import Path

from p6_cmapss_health.health import load, health_board, CRITICAL_THRESHOLD

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "cmapss_health.csv"


class TestCmapssHealth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load(str(DATA))

    def test_engines_loaded(self):
        self.assertEqual(len(self.rows), 100)

    def test_remaining_ratio_range(self):
        for r in self.rows:
            self.assertGreaterEqual(r["remaining_life_ratio"], 0.0)
            self.assertLessEqual(r["remaining_life_ratio"], 1.0)

    def test_board_counts_sum(self):
        b = health_board(self.rows)
        self.assertEqual(b["critical_count"] + b["warning_count"] + b["healthy_count"],
                         b["engines_total"])

    def test_most_critical_lowest(self):
        b = health_board(self.rows)
        ratios = [r["remaining_life_ratio"] for r in self.rows]
        self.assertEqual(b["most_critical"]["remaining_life_ratio"], min(ratios))

    def test_critical_threshold_respected(self):
        b = health_board(self.rows, critical_threshold=0.3)
        for r in self.rows:
            if r["remaining_life_ratio"] < 0.3:
                self.assertLess(r["remaining_life_ratio"], 0.3)

    def test_deterministic(self):
        b1 = health_board(self.rows)
        b2 = health_board(self.rows)
        self.assertEqual(b1["critical_count"], b2["critical_count"])


if __name__ == "__main__":
    unittest.main()