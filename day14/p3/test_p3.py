import json, os, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROLES = ["Research", "Data", "Model", "Build", "Observe", "Creative", "Chief"]


class TestP3(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(HERE, "agent_log_p3.json")) as f:
            self.log = json.load(f)
        with open(os.path.join(HERE, "README.md")) as f:
            self.readme = f.read()
        with open(os.path.join(HERE, "pipeline.py")) as f:
            self.runner = f.read()

    def test_seven_agents_in_order(self):
        self.assertEqual([s["role"] for s in self.log], ROLES)

    def test_step_fields(self):
        for s in self.log:
            for k in ("role", "input", "action", "output", "status"):
                self.assertIn(k, s)

    def test_steps_ok(self):
        self.assertTrue(all(s["status"] == "ok" for s in self.log))

    def test_score_range(self):
        out = next(s for s in self.log if s["role"] == "Model")["output"]
        self.assertGreaterEqual(out["digital_risk_0_100"], 0)
        self.assertLessEqual(out["digital_risk_0_100"], 100)
        self.assertIn(out["band"], ("LOW", "WATCH", "HIGH"))

    def test_readme_thinking_skills(self):
        sec = self.readme.split("## Thinking skills")[1].split("##")[0]
        skills = [l for l in sec.splitlines() if l.strip().startswith("- ")]
        self.assertGreaterEqual(len(skills), 7)

    def test_readme_prototype_and_dataset(self):
        self.assertIn("PROTOTYPE", self.readme)
        self.assertIn("http", self.readme)

    def test_runner_retries_once(self):
        self.assertIn("for _ in range(2)", self.runner)


if __name__ == "__main__":
    unittest.main()
