import importlib.util, json, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
PIECE = ROOT / "day11" / "p34_kuwait_battfade"
sys.path.insert(0, str(PIECE))
import battery
_s = importlib.util.spec_from_file_location("d11_p34_pipeline", PIECE / "pipeline.py")
pipeline = importlib.util.module_from_spec(_s)
_s.loader.exec_module(pipeline)
ROLES = ["Research", "Data", "Model", "Build", "Observe", "Creative", "Chief"]


class TestP34BattGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = pipeline.run()
        cls.payload = cls.res["payload"]
        cls.gate = cls.payload["gate"]
        cls.cells = pipeline.load_rows()

    def test_real_rows_from_severson(self):
        prov = pipeline.provenance()
        self.assertEqual(prov["rows"], 114314)
        self.assertEqual(prov["cells_in_cycles"], 140)
        self.assertIn("data.matr.io", prov["url"])
        self.assertIn("huggingface.co", prov["fetch_url"])
        self.assertIn("CC BY 4.0", prov["licence"])
        self.assertIn("HTML landing page", prov["canonical_error"])
        self.assertEqual(len(self.cells), 139)  # 140 catalog cells, one ends at cycle 0

    def test_gate_numbers(self):
        g = self.gate
        self.assertEqual(g["cells_monitored"], 94)
        self.assertEqual(g["alerts"], 90)
        self.assertEqual((g["hits"], g["missed_eol"], g["false_alarms"]), (79, 2, 10))
        self.assertEqual((g["eol_ah"], g["soh_threshold"], g["margin_pct"], g["cal_end"]),
                         (0.88, 0.80, 0.05, 100))
        self.assertEqual(g["lead_cycles_median"], 144)

    def test_per_cell_health_and_threshold(self):
        self.assertEqual(len(self.payload["per_cell"]), 94)
        self.assertEqual(self.gate["below_80_latest"], 81)
        for row in self.payload["per_cell"]:
            self.assertGreater(row["health_latest"], 0.0)
            self.assertLess(row["health_latest"], 1.2)
            self.assertEqual(row["outcome"] in ("hit", "miss", "false_alarm", "none"), True)

    def test_math_helpers(self):
        rows = [(c, 1.0 - 0.001 * c) for c in range(2, 200)]
        f = battery.fit(rows)
        self.assertAlmostEqual(f["slope"], -0.001, places=9)
        self.assertAlmostEqual(f["resid_sd"], 0.0, places=6)
        ev = battery.evaluate_cell(rows, 1.0)
        self.assertEqual(ev["alarm_cycle"], None)
        self.assertEqual(ev["eol_cycle"], 120)
        adv = self.payload["adversarial"]
        self.assertTrue(adv["passed"])
        self.assertIsNone(adv["alarm_before"])
        self.assertEqual(adv["alarm_after"], adv["injected_cycle"])
        dr = self.payload["drift"]
        self.assertEqual((dr["first_half"]["cells"], dr["second_half"]["cells"]), (47, 47))
        self.assertEqual(dr["slope_gap_pct"], 57.14)
        self.assertEqual(dr["health_gap"], 0.0008)

    def test_seven_agents_and_chief_reads_six_logs(self):
        steps = self.res["steps"]
        self.assertEqual([s["role"] for s in steps], ROLES)
        for s in steps:
            for k in ("role", "input", "action", "output", "status"):
                self.assertTrue(s.get(k) not in (None, "", {}, []))
            self.assertEqual(s["status"], "ok")
        chief = steps[-1]
        self.assertEqual(chief["input"]["logs_read"], ROLES[:6])
        self.assertTrue(chief["output"]["decision"].startswith("GO"))
        self.assertIn("KWD 3,800", chief["output"]["price"])
        self.assertTrue(chief["output"]["risk_killed"])

    def test_agent_log_file_written(self):
        log = json.loads((PIECE / "agent_log_p34.json").read_text())
        self.assertEqual([s["role"] for s in log["steps"]], ROLES)
        self.assertEqual([s["status"] for s in log["steps"]], ["ok"] * 7)
        self.assertEqual((log["day"], log["rows"], log["piece"]), (11, 114314, "P34"))
        self.assertIn("huggingface.co", log["url"])
        self.assertIn("data.matr.io", log["canonical_url"])


if __name__ == "__main__":
    unittest.main()
