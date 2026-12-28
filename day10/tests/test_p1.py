import importlib.util, json, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
PIECE = ROOT / "day10" / "p1_kuwait_gridwatch"
sys.path.insert(0, str(PIECE))
import grid
_s = importlib.util.spec_from_file_location("d10_p1_pipeline", PIECE / "pipeline.py")
pipeline = importlib.util.module_from_spec(_s)
_s.loader.exec_module(pipeline)
ROLES = ["Research", "Data", "Model", "Build", "Observe", "Creative", "Chief"]


class TestP1GridWatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = pipeline.run()
        cls.payload = cls.res["payload"]
        cls.rows = pipeline.load_rows()

    def test_real_rows_from_world_bank(self):
        self.assertEqual(len(self.rows), 35)
        prov = pipeline.provenance()
        self.assertEqual(prov["rows"], 35)
        self.assertIn("worldbank.org", prov["url"])
        self.assertIn("CC BY 4.0", prov["licence"])
        self.assertEqual((self.rows[0]["year"], self.rows[-1]["year"]), (1990, 2024))

    def test_latest_and_trend_numbers(self):
        tr = self.payload["trend"]
        self.assertEqual((tr["latest_year"], tr["latest_value"], tr["state"]),
                         (2024, 16626.02, "FLAT"))
        self.assertEqual(tr["cagr_5y_pct"], 1.556)

    def test_backtest_picks_naive_over_linear(self):
        bt = self.payload["backtest"][0]
        self.assertEqual((bt["year"], bt["linear"], bt["naive"]), (2024, 18055.81, 16496.2))
        self.assertEqual((bt["linear_err_pct"], bt["naive_err_pct"]), (8.6, 0.78))
        self.assertEqual(self.res["steps"][2]["output"]["selected_model"], "naive")
        self.assertEqual(self.payload["trend"]["forecast_next_year"], 16626.02)

    def test_math_state_and_fallback(self):
        self.assertEqual(grid.cagr_pct(100.0, 121.0, 2), 10.0)
        self.assertIsNone(grid.cagr_pct(0.0, 100.0, 2))
        self.assertEqual((grid.state(2.0), grid.state(1.99), grid.state(-1.0)),
                         ("GROWTH", "FLAT", "DECLINE"))
        self.assertEqual(self.payload["missing_years"], [])
        self.assertEqual(grid.evaluate(self.rows[:2])["state"], "INSUFFICIENT_DATA")
        self.assertEqual(grid.evaluate([])["state"], "INSUFFICIENT_DATA")

    def test_seven_agents_and_chief_reads_six_logs(self):
        steps = self.res["steps"]
        self.assertEqual([s["role"] for s in steps], ROLES)
        for s in steps:
            for k in ("role", "input", "action", "output", "status"):
                self.assertTrue(s.get(k) not in (None, "", {}, []))
        chief = steps[-1]
        self.assertEqual(chief["input"]["logs_read"], ROLES[:6])
        self.assertTrue(chief["output"]["decision"].startswith("GO"))
        self.assertIn("KWD 1,900", chief["output"]["price"])
        self.assertTrue(chief["output"]["risk_killed"])

    def test_agent_log_file_written(self):
        log = json.loads((PIECE / "agent_log_p1.json").read_text())
        self.assertEqual([s["role"] for s in log["steps"]], ROLES)
        self.assertEqual((log["day"], log["rows"]), (10, 35))
        self.assertIn("worldbank.org", log["url"])


if __name__ == "__main__":
    unittest.main()
