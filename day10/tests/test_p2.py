import importlib.util, json, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
PIECE = ROOT / "day10" / "p2_bahrain_heatdeck"
sys.path.insert(0, str(PIECE))
import weather
_s = importlib.util.spec_from_file_location("d10_p2_pipeline", PIECE / "pipeline.py")
pipeline = importlib.util.module_from_spec(_s)
_s.loader.exec_module(pipeline)
ROLES = ["Research", "Data", "Model", "Build", "Observe", "Creative", "Chief"]


class TestP2HeatDeck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = pipeline.run()
        cls.payload = cls.res["payload"]
        cls.rows = pipeline.load_rows()

    def test_real_rows_from_open_meteo(self):
        self.assertEqual(len(self.rows), 50)
        prov = pipeline.provenance()
        self.assertEqual(prov["rows"], 50)
        self.assertIn("archive-api.open-meteo.com", prov["url"])
        self.assertEqual((self.rows[0]["date"], self.rows[-1]["date"]),
                         ("2026-11-01", "2026-12-20"))

    def test_threshold_rules_are_stated(self):
        self.assertEqual(len(weather.RULES), 3)
        self.assertEqual(weather.MAX_POINTS, 7)
        self.assertEqual({r["code"]: r["value"] for r in weather.RULES},
                         {"HEAT": 35.0, "WIND": 25.0, "RAIN": 5.0})

    def test_peak_and_hazard_day_counts(self):
        self.assertEqual(self.payload["peak"]["date"], "2026-11-11")
        self.assertEqual(self.payload["peak"]["points"], 4)
        self.assertEqual(self.payload["peak"]["fired"], ["WIND", "RAIN"])
        self.assertEqual(self.payload["hazard_days"], {"HEAT": 7, "WIND": 10, "RAIN": 2})
        self.assertEqual((self.payload["any_hazard_days"], self.payload["peak"]["state"],
                          self.payload["last"]["state"]), (18, "WATCH", "WATCH"))

    def test_state_missing_and_fallback(self):
        self.assertEqual((weather.state(5), weather.state(2), weather.state(1)),
                         ("ALERT", "WATCH", "CLEAR"))
        row = {"date": "2026-01-01", "temperature_2m_max": None, "temperature_2m_min": 10.0,
               "precipitation_sum": 0.0, "wind_speed_10m_max": 26.0}
        self.assertTrue(weather.score_day(row)["missing"])
        res = weather.evaluate(self.rows[:3])
        self.assertEqual(res["decision"], "INSUFFICIENT_FEED")
        self.assertIsNone(res["peak"])

    def test_seven_agents_and_chief_reads_six_logs(self):
        steps = self.res["steps"]
        self.assertEqual([s["role"] for s in steps], ROLES)
        for s in steps:
            for k in ("role", "input", "action", "output", "status"):
                self.assertTrue(s.get(k) not in (None, "", {}, []))
        chief = steps[-1]
        self.assertEqual(chief["input"]["logs_read"], ROLES[:6])
        self.assertTrue(chief["output"]["decision"].startswith("GO"))
        self.assertIn("BHD 650", chief["output"]["price"])
        self.assertTrue(chief["output"]["risk_killed"])

    def test_agent_log_file_written(self):
        log = json.loads((PIECE / "agent_log_p2.json").read_text())
        self.assertEqual([s["role"] for s in log["steps"]], ROLES)
        self.assertEqual((log["day"], log["rows"]), (10, 50))
        self.assertIn("open-meteo.com", log["url"])


if __name__ == "__main__":
    unittest.main()
