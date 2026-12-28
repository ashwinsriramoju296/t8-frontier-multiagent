import importlib.util, json, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
PIECE = ROOT / "day10" / "p3_eu_renshare"
sys.path.insert(0, str(PIECE))
import ren
_s = importlib.util.spec_from_file_location("d10_p3_pipeline", PIECE / "pipeline.py")
pipeline = importlib.util.module_from_spec(_s)
_s.loader.exec_module(pipeline)
ROLES = ["Research", "Data", "Model", "Build", "Observe", "Creative", "Chief"]


class TestP3RenShare(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = pipeline.run()
        cls.payload = cls.res["payload"]
        cls.series = pipeline.load_series()

    def test_real_rows_from_eurostat(self):
        self.assertEqual(len(self.series), 6)
        self.assertEqual(sum(len(v) for v in self.series.values()), 96)
        prov = pipeline.provenance()
        self.assertEqual(prov["rows"], 96)
        self.assertIn("eurostat", prov["url"])
        self.assertIn("CC BY 4.0", prov["licence"])

    def test_target_and_gap_numbers(self):
        tr = self.payload["trend"]
        self.assertEqual((tr["latest_year"], tr["latest"]), (2025, 26.596))
        self.assertEqual((tr["gap_pp"], tr["required_cagr_pct"]), (15.904, 9.828))
        self.assertEqual((tr["actual_cagr_pct"], tr["linear_2030"]), (4.969, 29.33))
        self.assertEqual(tr["status"], "ALERT")

    def test_balance_latest_values(self):
        b = self.payload["balances"]
        self.assertEqual((b["REN_ELC"]["latest"], b["REN_HEAT_CL"]["latest"],
                          b["REN_TRA"]["latest"]), (49.933, 28.013, 10.399))
        self.assertEqual(b["REN_ELC"]["rows"], 22)
        self.assertEqual(b["REN_WHC_DHEAT_DCL"]["latest_year"], 2024)

    def test_holdout_math_and_fallback(self):
        bt = self.payload["backtest_2024"]
        self.assertEqual((bt["actual"], bt["linear"], bt["error_pp"]), (25.241, 24.38, 0.861))
        self.assertEqual(ren.cagr_pct(100.0, 121.0, 2), 10.0)
        self.assertIsNone(ren.cagr_pct(0.0, 1.0, 2))
        self.assertEqual(ren.evaluate({"REN": [(2024, 20.0), (2025, 21.0)]})["decision"],
                         "INSUFFICIENT_DATA")
        self.assertEqual(ren.evaluate({})["decision"], "INSUFFICIENT_DATA")

    def test_seven_agents_and_chief_reads_six_logs(self):
        steps = self.res["steps"]
        self.assertEqual([s["role"] for s in steps], ROLES)
        for s in steps:
            for k in ("role", "input", "action", "output", "status"):
                self.assertTrue(s.get(k) not in (None, "", {}, []))
        chief = steps[-1]
        self.assertEqual(chief["input"]["logs_read"], ROLES[:6])
        self.assertTrue(chief["output"]["decision"].startswith("GO"))
        self.assertIn("EUR 2,400", chief["output"]["price"])
        self.assertTrue(chief["output"]["risk_killed"])

    def test_agent_log_file_written(self):
        log = json.loads((PIECE / "agent_log_p3.json").read_text())
        self.assertEqual([s["role"] for s in log["steps"]], ROLES)
        self.assertEqual((log["day"], log["rows"]), (10, 96))
        self.assertIn("eurostat", log["url"])


if __name__ == "__main__":
    unittest.main()
