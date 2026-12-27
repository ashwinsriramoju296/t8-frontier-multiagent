import importlib.util
import json
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PIECE = ROOT / "d09_p1_kuwait_storagewatch"
sys.path.insert(0, str(PIECE))
import model  # noqa: E402
_spec = importlib.util.spec_from_file_location("p1_pipeline", PIECE / "pipeline.py")
pipeline = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pipeline)
ROLES = ["Research", "Data", "Model", "Build", "Observe", "Creative", "Chief"]
class TestP1StorageWatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = pipeline.run()
        cls.payload = cls.res["payload"]
        cls.rows = pipeline.load_rows()
    def test_real_rows_and_params(self):
        self.assertEqual(len(self.rows), 56)
        prov = pipeline.provenance()
        self.assertEqual(prov["rows"], 56)
        self.assertIn("power.larc.nasa.gov", prov["url"])
        self.assertIn("public domain", prov["licence"])
    def test_missing_cells_counted_from_fill_value(self):
        cov = self.payload["coverage"]
        self.assertEqual(cov["missing_cells"], 13)
        self.assertEqual(cov["coverage_pct"], 95.36)
        self.assertEqual(cov["missing_by_param"]["ALLSKY_SFC_SW_DWN"], 5)
    def test_threshold_rules_are_stated(self):
        self.assertEqual(len(model.RULES), 5)
        self.assertEqual(model.MAX_POINTS, 11)
        self.assertTrue(all(r["value"] > 0 for r in model.RULES))
    def test_period_peak_from_real_row(self):
        period = self.payload["period"]
        self.assertEqual(period["peak_date"], "20261201")
        self.assertEqual(period["peak"], 55)
        self.assertEqual(set(period["fired"]), {"SHELL_CORROSION", "BUND_FLOOD"})
    def test_current_window_lists_missing_days(self):
        current = self.payload["current"]
        self.assertEqual(current["missing_days"], ["20261225", "20261226"])
        self.assertEqual(current["valid_days"], 12)
        self.assertIn("reduced", current["confidence"])
        self.assertEqual(current["decision"], "WATCH")
    def test_fallback_when_rows_missing(self):
        params = ("T2M", "RH2M", "WS2M", "PRECTOTCORR", "ALLSKY_SFC_SW_DWN")
        blank = []
        for d in range(10, 20):
            row = {"date": "202612%02d" % d}
            row.update({k: model.FILL for k in params})
            blank.append(row)
        res = model.evaluate(blank)
        self.assertEqual(res["decision"], "INSUFFICIENT_FEED")
        self.assertEqual(res["confidence"], "none")
        self.assertIsNone(res["peak"])
        self.assertEqual(len(res["missing_days"]), 10)
    def test_state_boundaries(self):
        self.assertEqual(model.state(60), "ALERT")
        self.assertEqual(model.state(25), "WATCH")
        self.assertEqual(model.state(24), "CLEAR")
    def test_seven_agents_and_chief_reads_six_logs(self):
        steps = self.res["steps"]
        self.assertEqual([s["role"] for s in steps], ROLES)
        for s in steps:
            for key in ("role", "input", "action", "output", "status"):
                self.assertIn(key, s)
                self.assertTrue(s[key] not in ("", None, {}, []))
        chief = steps[-1]
        self.assertEqual(chief["input"]["logs_read"], ROLES[:6])
        self.assertTrue(chief["output"]["decision"].startswith("GO"))
        self.assertIn("KWD 2,400", chief["output"]["price"])
        self.assertTrue(chief["output"]["risk_killed"])
    def test_agent_log_file_written(self):
        log = json.loads((PIECE / "agent_log_p1.json").read_text())
        self.assertEqual([s["role"] for s in log["steps"]], ROLES)
        self.assertEqual(log["rows"], 56)
        self.assertIn("power.larc.nasa.gov", log["url"])
if __name__ == "__main__":
    unittest.main()
