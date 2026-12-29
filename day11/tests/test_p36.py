import importlib.util, json, math, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
PIECE = ROOT / "day11" / "p36_eu_engineslot"
sys.path.insert(0, str(PIECE))
import cmapss
_s = importlib.util.spec_from_file_location("d11_p36_pipeline", PIECE / "pipeline.py")
pipeline = importlib.util.module_from_spec(_s)
_s.loader.exec_module(pipeline)
ROLES = ["Research", "Data", "Model", "Build", "Observe", "Creative", "Chief"]


class TestP36EngineSlot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = pipeline.run()
        cls.payload = cls.res["payload"]
        cls.gate = cls.payload["gate"]
        cls.train_rows, cls.test_rows, cls.true_rul = pipeline.load_rows()

    def test_real_rows_from_nasa(self):
        prov = pipeline.provenance()
        self.assertEqual((prov["train_rows"], prov["test_rows"], prov["test_units"]),
                         (20631, 13096, 100))
        self.assertIn("data.nasa.gov", prov["url"])
        self.assertIn("public domain", prov["licence"])
        self.assertEqual(len(self.train_rows), 20631)
        self.assertEqual(len(self.test_rows), 13096)
        self.assertEqual(len(self.true_rul), 100)
        self.assertEqual(len(set(r[0] for r in self.train_rows)), 100)

    def test_rul_metrics(self):
        g = self.gate
        self.assertEqual(g["test_units"], 100)
        self.assertEqual((g["rmse"], g["mae"], g["nasa_score"]), (17.9, 14.24, 295.88))
        self.assertEqual(g["max_error_abs"], 47.68)
        self.assertEqual(g["model"], {"features": 45, "train_rows": 20631, "train_units": 100,
                                     "rul_cap": 125.0, "ridge": 1.0, "sensors_used": 15})

    def test_maintenance_slot_gate(self):
        g = self.gate
        self.assertEqual((g["window_cycles"], g["slot_half"]), (45.0, 10))
        self.assertEqual((g["flagged_units"], g["hits"], g["false_flags"], g["missed"]),
                         (25, 25, 0, 3))
        self.assertEqual(g["true_in_window"], 28)
        self.assertEqual(len(self.payload["units"]), 25)
        first = self.payload["units"][0]
        self.assertEqual((first["unit"], first["last_cycle"], first["predicted_rul"],
                          first["true_rul"], first["slot_window"], first["hit"]),
                         (20, 184, 14.1, 16, [188, 208], True))
        self.assertTrue(all(u["hit"] for u in self.payload["units"]))

    def test_drift_adversarial_and_math(self):
        dr = self.payload["drift"]
        self.assertEqual(dr["sensors_checked"], 21)
        self.assertEqual(dr["top_drift"]["sensor"], 4)
        self.assertEqual(dr["top_drift"]["change_pct"], 0.46)
        adv = self.payload["adversarial"]
        self.assertEqual((adv["sensor_frozen"], adv["rmse_base"], adv["rmse_frozen"],
                          adv["rmse_change"], adv["passed"]), (9, 17.9, 18.18, 0.27, True))
        self.assertAlmostEqual(cmapss.nasa_score([0.0]), 0.0)
        self.assertAlmostEqual(cmapss.nasa_score([-13.0]), math.exp(-1) - 1, places=9)
        self.assertAlmostEqual(cmapss.nasa_score([10.0]), math.exp(1) - 1, places=9)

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
        self.assertIn("EUR 6,200", chief["output"]["price"])
        self.assertTrue(chief["output"]["risk_killed"])

    def test_agent_log_file_written(self):
        log = json.loads((PIECE / "agent_log_p36.json").read_text())
        self.assertEqual([s["role"] for s in log["steps"]], ROLES)
        self.assertEqual([s["status"] for s in log["steps"]], ["ok"] * 7)
        self.assertEqual((log["day"], log["rows"], log["piece"]), (11, 20631, "P36"))
        self.assertIn("data.nasa.gov", log["url"])


if __name__ == "__main__":
    unittest.main()
