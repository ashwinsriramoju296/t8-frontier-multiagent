import json, os, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = json.load(open(os.path.join(HERE, "agent_log_p2.json")))
README = open(os.path.join(HERE, "README.md")).read()
ROLES = ["Research", "Data", "Model", "Build", "Observe", "Creative", "Chief"]


def out(role):
    return [s for s in LOG if s["role"] == role][0]["output"]


class TestP2(unittest.TestCase):
    def test_seven_steps(self):
        self.assertEqual(len(LOG), 7)

    def test_role_order(self):
        self.assertEqual([s["role"] for s in LOG], ROLES)

    def test_step_fields(self):
        for s in LOG:
            for k in ("role", "input", "action", "output", "status"):
                self.assertTrue(s.get(k))

    def test_all_ok(self):
        self.assertTrue(all(s["status"] == "ok" for s in LOG))

    def test_real_number(self):
        d = out("Data")
        self.assertIn("mobile 2025=126.55", d)
        self.assertIn("internet 2025=94.58", d)

    def test_chief_decision_risk(self):
        c = out("Chief").lower()
        self.assertIn("decision=", c)
        self.assertIn("risk=", c)

    def test_observe_production_check(self):
        self.assertIn("production", out("Observe").lower())

    def test_pricing_eur(self):
        self.assertIn("EUR", README)
        low = README.lower()
        for w in ("buyer", "channel", "includes"):
            self.assertIn(w, low)


if __name__ == "__main__":
    unittest.main()
