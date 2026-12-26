import importlib.util
import json
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location("pipeline_p1", Path(__file__).resolve().parents[1] / "p1_kuwait_airsec" / "pipeline.py")
p1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p1)

ROLES = ["Research", "Data", "Model", "Build", "Observe", "Creative", "Chief"]


class TestP1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = p1.load_data()
        cls.res = p1.run()

    def test_sample_has_120_hours(self):
        self.assertEqual(self.data["hours"], 120)
        self.assertEqual(len(self.data["pm10"]), 120)
        self.assertEqual(len(self.data["pm2_5"]), 120)

    def test_times_are_hourly(self):
        ts = p1.times(self.data)
        self.assertEqual(len(ts), 120)
        self.assertEqual(ts[0], "2026-12-24T00:00")
        self.assertEqual(ts[-1], "2026-12-28T23:00")

    def test_real_pm10_and_pm25_summary(self):
        s = self.res["summary"]
        self.assertEqual(s["pm10_max"], 365.1)
        self.assertEqual(s["pm10_mean"], 109.25)
        self.assertEqual(s["pm25_max"], 98.3)
        self.assertEqual(s["pm25_mean"], 55.71)

    def test_hazard_ratio_from_raw(self):
        pm10, pm25 = self.data["pm10"], self.data["pm2_5"]
        hz = max(max(a / 45.0, b / 15.0) for a, b in zip(pm10, pm25))
        self.assertAlmostEqual(self.res["summary"]["hazard_max"], round(hz, 2), places=2)
        self.assertEqual(self.res["summary"]["peak_time"], "2026-12-24T14:00")

    def test_severe_hours_use_two_hour_persistence(self):
        s = self.res["summary"]
        self.assertEqual(s["severe_hours"], 42)
        self.assertEqual(s["watch_hours"], 120)

    def test_forecast_peak(self):
        s = self.res["summary"]
        self.assertEqual(s["forecast_peak_time"], "2026-12-26T08:00")
        self.assertEqual(s["forecast_max_hazard"], 6.55)
        self.assertEqual(s["forecast_peak_risk"], 82)

    def test_data_quality_clean(self):
        q = self.res["quality"]
        self.assertEqual(q["gaps"], 0)
        self.assertEqual(q["bad_values"], 0)
        self.assertEqual(q["coverage_pct"], 100.0)

    def test_seven_agents_with_required_fields(self):
        steps = self.res["steps"]
        self.assertEqual([s["role"] for s in steps], ROLES)
        for s in steps:
            for key in ("role", "input", "action", "output", "status"):
                self.assertIn(key, s)
                self.assertTrue(s[key] not in ("", None, {}, []))

    def test_chief_ends_with_decision_risk_next_action(self):
        chief = self.res["steps"][-1]["output"]
        self.assertIn("decision", chief)
        self.assertIn("risk_killed", chief)
        self.assertIn("next_action", chief)
        self.assertTrue(chief["decision"].startswith("GO"))
        self.assertIn("KWD", chief["price"])

    def test_agent_log_written(self):
        log = json.loads((Path(__file__).resolve().parents[1] / "agent_log_p1.json").read_text())
        self.assertEqual(len(log["steps"]), 7)
        self.assertEqual([s["role"] for s in log["steps"]], ROLES)
        self.assertTrue(all(s["output"] for s in log["steps"]))


if __name__ == "__main__":
    unittest.main()
