import importlib.util
import json
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location("pipeline_p2", Path(__file__).resolve().parents[1] / "p2_bahrain_shelfvision" / "pipeline.py")
p2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p2)

ROLES = ["Research", "Data", "Model", "Build", "Observe", "Creative", "Chief"]


class TestP2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = p2.load_data()
        cls.res = p2.run()

    def test_sample_has_eight_products_with_images(self):
        prods = self.data["products"]
        self.assertEqual(len(prods), 8)
        self.assertTrue(all(p["image_url"].startswith("https://images.openfoodfacts.org/") for p in prods))

    def test_color_class_rule(self):
        rows = {r["code"]: r for r in self.res["audit"]["rows"]}
        self.assertEqual(rows["5449000000996"]["color_class"], "red")
        self.assertEqual(rows["8076800195057"]["color_class"], "neutral")
        self.assertEqual(rows["3245412567216"]["color_class"], "red")

    def test_red_pack_over_good_grade_flagged(self):
        a = self.res["audit"]
        self.assertEqual(a["review"], 1)
        self.assertEqual(a["flagged"], ["3245412567216"])
        row = [r for r in a["rows"] if r["code"] == "3245412567216"][0]
        self.assertEqual(row["reasons"], ["red_pack_over_good_grade"])
        self.assertEqual(row["grade"], "c")
        self.assertAlmostEqual(row["red_share"], 0.495, places=3)

    def test_no_green_cue_packs(self):
        self.assertEqual(self.res["audit"]["green_cue_products"], 0)

    def test_grades_distribution(self):
        grades = {}
        for p in self.data["products"]:
            grades[p["nutriscore_grade"]] = grades.get(p["nutriscore_grade"], 0) + 1
        self.assertEqual(grades, {"e": 6, "a": 1, "c": 1})
        self.assertEqual(self.res["audit"]["ok"], 7)

    def test_nova_four_count(self):
        self.assertEqual(sum(1 for p in self.data["products"] if p["nova_group"] == 4), 7)
        self.assertEqual(self.res["steps"][1]["output"]["nova4"], 7)

    def test_observe_image_coverage(self):
        obs = self.res["observe"]
        self.assertEqual(obs["images_present"], 8)
        self.assertEqual(obs["coverage_pct"], 100.0)
        self.assertEqual(obs["min_image_side_px"], 151)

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
        self.assertIn("BHD", chief["price"])
        self.assertTrue(chief["risk_killed"])
        self.assertTrue(chief["next_action"])

    def test_agent_log_written(self):
        log = json.loads((Path(__file__).resolve().parents[1] / "agent_log_p2.json").read_text())
        self.assertEqual(len(log["steps"]), 7)
        self.assertEqual([s["role"] for s in log["steps"]], ROLES)
        self.assertTrue(all(s["output"] for s in log["steps"]))


if __name__ == "__main__":
    unittest.main()
