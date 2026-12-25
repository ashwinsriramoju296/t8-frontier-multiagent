import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

NEED = ["winequality-red.csv", "titanic.csv", "wdbc.data"]
HAVE = all(os.path.exists(os.path.join(ROOT, "data", f)) for f in NEED)
SKIP = "run fetch_data.sh to build data/"

import pieces  # noqa: E402
from agents import ROLES, AgentRun  # noqa: E402


class TestAgentContract(unittest.TestCase):
    def test_unknown_role_rejected(self):
        run = AgentRun("X", "t")
        with self.assertRaises(ValueError):
            run.step("manager", "act", "out")

    def test_require_seven_fails_early(self):
        run = AgentRun("X", "t")
        run.step("research", "act", "out")
        with self.assertRaises(RuntimeError):
            run.require_seven()

    def test_blocked_steps_do_not_count(self):
        run = AgentRun("X", "t")
        for r in ROLES:
            run.fail(r, "act", "no host")
        self.assertEqual(run.coverage(), 0)


@unittest.skipUnless(HAVE, SKIP)
class TestP16Kuwait(unittest.TestCase):
    def setUp(self):
        self.r = pieces.p16_kuwait_wine()

    def test_seven_agents(self):
        self.assertEqual(self.r["log"].coverage(), 7)

    def test_real_rows(self):
        self.assertEqual(self.r["result"]["rows"], 1599)

    def test_high_quality_positive(self):
        self.assertGreater(self.r["result"]["high_quality"], 0)

    def test_shortlist_ten(self):
        self.assertEqual(self.r["result"]["shortlist"], 10)


@unittest.skipUnless(HAVE, SKIP)
class TestP17Bahrain(unittest.TestCase):
    def setUp(self):
        self.r = pieces.p17_bahrain_titanic()

    def test_seven_agents(self):
        self.assertEqual(self.r["log"].coverage(), 7)

    def test_real_rows(self):
        self.assertEqual(self.r["result"]["rows"], 891)

    def test_survivors(self):
        self.assertEqual(self.r["result"]["survivors"], 342)


@unittest.skipUnless(HAVE, SKIP)
class TestP18Monaco(unittest.TestCase):
    def setUp(self):
        self.r = pieces.p18_monaco_cancer()

    def test_seven_agents(self):
        self.assertEqual(self.r["log"].coverage(), 7)

    def test_real_rows(self):
        self.assertEqual(self.r["result"]["rows"], 569)

    def test_flagged_positive(self):
        self.assertGreater(self.r["result"]["flagged"], 0)

    def test_logs_written(self):
        out = self.r["log"].write(os.path.join(ROOT, "logs", "agent_log_P18.json"))
        d = json.load(open(out))
        self.assertEqual(d["agents_ok"], 7)
        self.assertEqual(len(d["steps"]), 7)


if __name__ == "__main__":
    unittest.main(verbosity=2)