import importlib.util
import json
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location("pipeline_p3", Path(__file__).resolve().parents[1] / "p3_monaco_fxsentry" / "pipeline.py")
p3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p3)

ROLES = ["Research", "Data", "Model", "Build", "Observe", "Creative", "Chief"]


class TestP3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = p3.load_data()
        cls.res = p3.run()

    def test_sample_has_40_days_and_4_pairs(self):
        self.assertEqual(len(self.data["dates"]), 40)
        self.assertEqual(self.data["dates"][0], "2026-10-30")
        self.assertEqual(self.data["dates"][-1], "2026-12-24")
        self.assertEqual(sorted(self.data["series"]), ["CHF", "GBP", "JPY", "USD"])
        self.assertTrue(all(len(v) == 40 for v in self.data["series"].values()))

    def test_usd_change_and_drawdown(self):
        usd = self.res["summary"]["USD"]
        self.assertEqual(usd["start"], 1.1172)
        self.assertEqual(usd["end"], 1.0695)
        self.assertEqual(usd["change_pct"], -4.27)
        self.assertEqual(usd["max_drawdown_pct"], -5.23)

    def test_volatility_ranking(self):
        s = self.res["summary"]
        self.assertEqual(s["JPY"]["vol_ann_pct"], 6.23)
        self.assertEqual(s["GBP"]["vol_ann_pct"], 2.39)
        top_vol = max(s, key=lambda p: s[p]["vol_ann_pct"])
        self.assertEqual(top_vol, "JPY")

    def test_gbp_and_chf_changes(self):
        s = self.res["summary"]
        self.assertEqual(s["GBP"]["change_pct"], 0.41)
        self.assertEqual(s["CHF"]["change_pct"], 0.6)

    def test_narrative_uses_real_numbers(self):
        self.assertIn("40 business days", self.res["text"])
        self.assertIn("4.27%", self.res["text"])
        self.assertIn("1.0695", self.res["text"])
        self.assertIn("6.23%", self.res["text"])

    def test_traceability_check_passes(self):
        tr = self.res["steps"][5]["output"]["traceability"]
        self.assertEqual(tr["untraceable"], [])
        self.assertGreater(tr["numbers_checked"], 8)

    def test_observe_publication_lag(self):
        obs = self.res["observe"]
        self.assertEqual(obs["missing_observations"], 0)
        self.assertTrue(obs["sorted_unique"])
        self.assertEqual(obs["lag_days"], 2)
        self.assertEqual(obs["status"], "ok")

    def test_verdict_hedge_review(self):
        self.assertEqual(self.res["steps"][3]["output"]["verdict"], "HEDGE_REVIEW")
        self.assertEqual(self.res["steps"][3]["output"]["top_vol"], "JPY")

    def test_seven_agents_with_required_fields(self):
        steps = self.res["steps"]
        self.assertEqual([s["role"] for s in steps], ROLES)
        for s in steps:
            for key in ("role", "input", "action", "output", "status"):
                self.assertIn(key, s)
                self.assertTrue(s[key] not in ("", None, {}, []))

    def test_chief_ends_with_decision_risk_next_action(self):
        chief = self.res["steps"][-1]["output"]
        self.assertTrue(chief["decision"].startswith("GO"))
        self.assertIn("EUR", chief["price"])
        self.assertTrue(chief["risk_killed"])
        self.assertTrue(chief["next_action"])

    def test_agent_log_written(self):
        log = json.loads((Path(__file__).resolve().parents[1] / "agent_log_p3.json").read_text())
        self.assertEqual(len(log["steps"]), 7)
        self.assertEqual([s["role"] for s in log["steps"]], ROLES)
        self.assertTrue(all(s["output"] for s in log["steps"]))


if __name__ == "__main__":
    unittest.main()
