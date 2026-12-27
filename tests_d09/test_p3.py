import json
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PIECE = ROOT / "d09_p3_monaco_clintriage"
sys.path.insert(0, str(PIECE))
import clf  # noqa: E402
import importlib.util
_spec = importlib.util.spec_from_file_location("p3_pipeline", PIECE / "pipeline.py")
pipeline = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pipeline)
ROLES = ["Research", "Data", "Model", "Build", "Observe", "Creative", "Chief"]
class TestP3ClinTriage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = pipeline.run()
        cls.payload = cls.res["payload"]
        cls.rows, cls.dropped = clf.load(str(ROOT / "data" / "d09" / "cleveland.data"))
    def test_real_rows_and_missing(self):
        self.assertEqual(self.payload["dataset"]["rows"], 303)
        self.assertEqual(len(self.rows), 297)
        self.assertEqual(self.dropped, 6)
        self.assertIn("CC BY 4.0", self.payload["dataset"]["licence"])
    def test_deterministic_split(self):
        train, test = clf.split(self.rows)
        self.assertEqual((len(train), len(test)), (198, 99))
        self.assertEqual(self.payload["test_rows"], 99)
        self.assertEqual(self.payload["test_positives"], 45)
    def test_auroc_math(self):
        self.assertEqual(clf.auroc([0.9, 0.8, 0.2, 0.1], [1, 1, 0, 0]), 1.0)
        self.assertEqual(clf.auroc([0.1, 0.2, 0.8, 0.9], [1, 1, 0, 0]), 0.0)
        self.assertEqual(clf.auroc([0.5, 0.5], [1, 0]), 0.5)
    def test_metrics_from_confusion(self):
        m = clf.metrics([0.9, 0.1, 0.9, 0.1], [1, 0, 0, 1], 0.5)
        self.assertEqual((m["tp"], m["fp"], m["tn"], m["fn"]), (1, 1, 1, 1))
        self.assertEqual(m["accuracy"], 0.5)
        self.assertEqual(m["sensitivity"], 0.5)
        self.assertEqual(m["specificity"], 0.5)
    def test_model_and_baseline_on_same_rows(self):
        train, test = clf.split(self.rows)
        _, _, tr_n, te_n = clf.scale(train, test)
        w, b = clf.fit(tr_n)
        scores = clf.predict(w, b, te_n)
        base = clf.baseline(test)
        self.assertEqual(len(scores), len(base))
        self.assertEqual(len(scores), len(te_n))
        model = clf.metrics(scores, [y for _, y in te_n], 0.5)
        baseline = clf.metrics(base, [y for _, y in te_n], 1.0)
        self.assertEqual(model, self.payload["model"])
        self.assertEqual(baseline, self.payload["baseline"])
        self.assertGreater(model["auroc"], baseline["auroc"])
        self.assertGreater(model["sensitivity"], baseline["sensitivity"])
    def test_baseline_is_oldpeak_threshold(self):
        test = [([0.0] * 13, 1)]
        test[0][0][9] = 2.5
        self.assertEqual(clf.baseline(test), [2.5])
        self.assertEqual(clf.metrics([2.5], [1], 1.0)["tp"], 1)
        self.assertEqual(clf.metrics([0.9], [1], 1.0)["fn"], 1)
    def test_fit_is_reproducible(self):
        train, _ = clf.split(self.rows)
        _, _, tr_n, _ = clf.scale(train, train)
        w1, b1 = clf.fit(tr_n)
        w2, b2 = clf.fit(tr_n)
        self.assertEqual(w1, w2)
        self.assertEqual(b1, b2)
    def test_seven_agents_and_chief_reads_six_logs(self):
        steps = self.res["steps"]
        self.assertEqual([s["role"] for s in steps], ROLES)
        self.assertEqual(steps[-1]["input"]["logs_read"], ROLES[:6])
        chief = steps[-1]["output"]
        self.assertTrue(chief["decision"].startswith("GO"))
        self.assertIn("EUR 2,100", chief["price"])
    def test_agent_log_file_written(self):
        log = json.loads((PIECE / "agent_log_p3.json").read_text())
        self.assertEqual([s["role"] for s in log["steps"]], ROLES)
        self.assertEqual(log["rows"], 303)
        self.assertEqual(log["licence"], "CC BY 4.0 (UCI Machine Learning Repository)")
if __name__ == "__main__":
    unittest.main()
