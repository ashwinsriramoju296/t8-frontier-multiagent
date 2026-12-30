import json, os, importlib.util, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P1 = os.path.join(ROOT, "day12", "p1_kw_medicalai")

def load():
    spec = importlib.util.spec_from_file_location("p1m", os.path.join(P1, "pipeline.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

class TestP1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load()
        cls.res = cls.m.run()

    def test_data_file_exists(self):
        path = os.path.join(ROOT, "data", "d12", "p1", "kuwait_beds.json")
        self.assertTrue(os.path.exists(path))
        with open(path) as f:
            d = json.load(f)
        self.assertGreaterEqual(len(d), 10)

    def test_seven_agent_logs(self):
        logdir = os.path.join(P1, "logs")
        for name in ["research","data","model","build","observe","creative","chief"]:
            p = os.path.join(logdir, f"agent_{name}.json")
            self.assertTrue(os.path.exists(p), p)
            with open(p) as f:
                e = json.load(f)
            self.assertEqual(e["status"], "ok")

    def test_combined_log(self):
        p = os.path.join(P1, "logs", "agent_log_p1.json")
        self.assertTrue(os.path.exists(p))
        with open(p) as f:
            d = json.load(f)
        self.assertEqual(len(d), 7)

    def test_model_holdout(self):
        with open(os.path.join(P1, "logs", "agent_model.json")) as f:
            m = json.load(f)
        self.assertIn("linear_holdout_err_pct", m["output"])
        self.assertGreaterEqual(m["output"]["linear_holdout_err_pct"], 0)

    def test_chief_decision(self):
        with open(os.path.join(P1, "logs", "agent_chief.json")) as f:
            c = json.load(f)
        self.assertEqual(c["output"]["decision"], "GO")
        self.assertIn("KWD", c["output"]["price"])

    def test_run_returns_seven(self):
        self.assertEqual(self.res["agents"], 7)

if __name__ == "__main__":
    unittest.main()
