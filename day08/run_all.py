#!/usr/bin/env python3
"""Run all 3 Track 8 day 8 prototypes and the test suite.

Usage from the repo root:
    python3 day08/run_all.py          # committed live samples, offline
    python3 day08/run_all.py --live   # fetch live datasets again
"""
import importlib.util
import json
import sys
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent
LIVE = "--live" in sys.argv


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, BASE / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    pieces = [
        ("p1", "p1_kuwait_airsec/pipeline.py"),
        ("p2", "p2_bahrain_shelfvision/pipeline.py"),
        ("p3", "p3_monaco_fxsentry/pipeline.py"),
    ]
    results = []
    for name, rel in pieces:
        mod = load(name, rel)
        res = mod.run(live=LIVE)
        out = BASE / ("run_p%s.json" % name[-1])
        out.write_text(json.dumps(res["payload"], indent=1))
        results.append({"piece": name, "prototype": res["prototype"], "agents": len(res["log"]),
                        "chief": res["steps"][-1]["output"]})
        print("%s %s agents=%d wrote=%s" % (name, res["prototype"], len(res["log"]), out.name))
        print("  chief:", res["steps"][-1]["output"]["decision"])
    suite = unittest.defaultTestLoader.discover(str(BASE / "tests"), pattern="test_*.py")
    runner = unittest.TextTestRunner(verbosity=1).run(suite)
    passed = runner.testsRun - len(runner.failures) - len(runner.errors)
    print("TESTS %d/%d passed" % (passed, runner.testsRun))
    (BASE / "run_summary.json").write_text(json.dumps({"live": LIVE, "prototypes": results,
                                                       "tests_passed": passed, "tests_total": runner.testsRun}, indent=1))
    return 0 if runner.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
