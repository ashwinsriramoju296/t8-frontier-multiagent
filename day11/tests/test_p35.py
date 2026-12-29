import importlib.util, json, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
PIECE = ROOT / "day11" / "p35_bahrain_sepsisgate"
sys.path.insert(0, str(PIECE))
import sepsis
_s = importlib.util.spec_from_file_location("d11_p35_pipeline", PIECE / "pipeline.py")
pipeline = importlib.util.module_from_spec(_s)
_s.loader.exec_module(pipeline)
ROLES = ["Research", "Data", "Model", "Build", "Observe", "Creative", "Chief"]


class TestP35SepsisGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = pipeline.run()
        cls.payload = cls.res["payload"]
        cls.gate = cls.payload["gate"]
        cls.stays = pipeline.load_rows()

    def test_real_stays_from_physionet(self):
        prov = pipeline.provenance()
        self.assertEqual(prov["stays"], 60)
        self.assertEqual(prov["rows"], 2310)
        self.assertEqual(prov["sepsis_stays"], 11)
        self.assertIn("physionet.org", prov["url"])
        self.assertIn("Open Data Commons Attribution", prov["licence"])
        self.assertEqual(len(self.stays), 60)
        self.assertEqual(sum(len(s["rows"]) for s in self.stays), 2310)

    def test_gate_numbers(self):
        g = self.gate
        self.assertEqual((g["stays"], g["hours"], g["septic_stays"]), (60, 2310, 11))
        self.assertEqual((g["detected_early"], g["missed"], g["missed_late"]), (4, 7, 0))
        self.assertEqual((g["false_alarm_stays"], g["false_alarm_hours"],
                          g["non_sepsis_hours"]), (16, 240, 2204))
        self.assertEqual(g["false_alarm_rate"], 0.1089)
        self.assertEqual((g["lead_mean_hours"], g["lead_median_hours"]), (101.5, 79.5))
        self.assertEqual((g["lead_min_hours"], g["lead_max_hours"], g["early_6h"]),
                         (8, 239, 4))
        self.assertEqual((g["alarm_score"], g["alarm_consecutive"]), (3, 2))

    def test_second_metric_auroc_and_math(self):
        self.assertEqual(self.gate["auroc"], 0.5535)
        self.assertEqual(sepsis.auroc([0, 1, 1, 2], [0, 0, 1, 1]), 0.875)
        self.assertEqual(sepsis.sirs_map_score(
            {"HR": 75, "Temp": 37, "Resp": 16, "WBC": 7, "MAP": 80}), 0)
        self.assertEqual(sepsis.sirs_map_score(
            {"HR": 105, "Temp": 38.6, "Resp": 24, "WBC": 7, "MAP": 80}), 3)
        adv = self.payload["adversarial"]
        self.assertEqual((adv["normal_score"], adv["three_abnormal_score"], adv["passed"]),
                         (0, 3, True))

    def test_drift_and_early_stays(self):
        dr = self.payload["drift"]
        a, b = dr["first_half"], dr["second_half"]
        self.assertEqual((a["stays"], a["septic_stays"], a["detected_early"]), (30, 6, 2))
        self.assertEqual((b["stays"], b["septic_stays"], b["detected_early"]), (30, 5, 2))
        self.assertEqual((a["false_alarm_stays"], b["false_alarm_stays"]), (9, 7))
        self.assertEqual(dr["hr_gap"], 5.54)
        self.assertEqual(dr["septic_gap"], 1)
        early = [x for x in self.payload["per_stay"] if x["outcome"] == "early"]
        self.assertEqual(len(early), 4)
        self.assertEqual(sorted(x["lead_hours"] for x in early), [8, 48, 111, 239])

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
        self.assertIn("BHD 2,600", chief["output"]["price"])
        self.assertTrue(chief["output"]["risk_killed"])

    def test_agent_log_file_written(self):
        log = json.loads((PIECE / "agent_log_p35.json").read_text())
        self.assertEqual([s["role"] for s in log["steps"]], ROLES)
        self.assertEqual([s["status"] for s in log["steps"]], ["ok"] * 7)
        self.assertEqual((log["day"], log["rows"], log["piece"]), (11, 2310, "P35"))
        self.assertIn("physionet.org", log["url"])


if __name__ == "__main__":
    unittest.main()
