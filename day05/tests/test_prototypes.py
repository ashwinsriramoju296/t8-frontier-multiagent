import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

NEED = ["mitdb_beats_101_102.json", "neows_2026-12-24.json", "tox21_100.csv"]
HAVE = all(os.path.exists(os.path.join(ROOT, "data", f)) for f in NEED)
SKIP = "run make_data.py to build data/"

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
class TestP13Monaco(unittest.TestCase):
    def setUp(self):
        self.r = pieces.p13_monaco()

    def test_seven_agents(self):
        self.assertEqual(self.r["log"].coverage(), 7)

    def test_real_feed_shape(self):
        self.assertEqual(self.r["result"]["counts"]["P1"] + self.r["result"]["counts"]["P2"]
                         + self.r["result"]["counts"]["P3"], 5)

    def test_tiers_are_known(self):
        for o in self.r["queue"]:
            self.assertIn(o["tier"], ("P1", "P2", "P3"))

    def test_queue_sorted_by_score(self):
        scores = [o["score"] for o in self.r["queue"]]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_nearest_is_actually_nearest(self):
        nearest = min(self.r["queue"], key=lambda o: o["lunar"])
        self.assertEqual(nearest["name"], self.r["result"]["nearest"])


@unittest.skipUnless(HAVE, SKIP)
class TestP14EU(unittest.TestCase):
    def setUp(self):
        self.r = pieces.p14_eu_fleet()

    def test_seven_agents(self):
        self.assertEqual(self.r["log"].coverage(), 7)

    def test_segment_count(self):
        self.assertGreaterEqual(self.r["result"]["segments"], 12)

    def test_flagged_is_subset(self):
        self.assertLessEqual(self.r["result"]["flagged"], self.r["result"]["segments"])


@unittest.skipUnless(HAVE, SKIP)
class TestP15Kuwait(unittest.TestCase):
    def setUp(self):
        self.r = pieces.p15_kuwait_repurpose()

    def test_seven_agents(self):
        self.assertEqual(self.r["log"].coverage(), 7)

    def test_candidates_are_single_receptor(self):
        for c in self.r["result"]["top"]:
            self.assertLessEqual(c["sr_positives"], c["sr_labelled"])

    def test_cleanliness_bounds(self):
        for c in self.r["result"]["top"]:
            self.assertGreaterEqual(c["cleanliness"], 0.0)
            self.assertLessEqual(c["cleanliness"], 1.0)

    def test_shortlist_sorted(self):
        cl = [c["cleanliness"] for c in self.r["result"]["top"]]
        self.assertEqual(cl, sorted(cl, reverse=True))

    def test_logs_written(self):
        out = self.r["log"].write(os.path.join(ROOT, "logs", "agent_log_P15.json"))
        d = json.load(open(out))
        self.assertEqual(d["agents_ok"], 7)
        self.assertEqual(len(d["steps"]), 7)


if __name__ == "__main__":
    unittest.main(verbosity=2)
