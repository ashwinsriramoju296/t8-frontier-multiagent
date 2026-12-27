#!/usr/bin/env python3
"""Run the 3 Track 8 day 9 prototypes and the day 9 test suite.

    python3 fetch_d09.py
    python3 d09_run_all.py
"""
import importlib.util
import json
import sys
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent
PIECES = [
    ("p1", "d09_p1_kuwait_storagewatch/pipeline.py"),
    ("p2", "d09_p2_bahrain_yardlogic/pipeline.py"),
    ("p3", "d09_p3_monaco_clintriage/pipeline.py"),
]


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, BASE / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    summary = []
    for name, rel in PIECES:
        res = load(name, rel).run()
        out = BASE / ("d09_%s_payload.json" % name)
        out.write_text(json.dumps(res["payload"], indent=1))
        chief = res["steps"][-1]["output"]
        summary.append({"piece": name, "prototype": res["prototype"],
                        "agents": len(res["steps"]), "decision": chief["decision"],
                        "price": chief["price"]})
        print("%s %s agents=%d -> %s" % (name, res["prototype"], len(res["steps"]), out.name))
    suite = unittest.defaultTestLoader.discover(str(BASE / "tests_d09"),
                                                pattern="test_*.py", top_level_dir=str(BASE))
    runner = unittest.TextTestRunner(verbosity=1).run(suite)
    passed = runner.testsRun - len(runner.failures) - len(runner.errors)
    print("TESTS %d/%d passed" % (passed, runner.testsRun))
    (BASE / "d09_run_summary.json").write_text(json.dumps(
        {"date": "2026-12-27", "prototypes": summary,
         "tests_passed": passed, "tests_total": runner.testsRun}, indent=1))
    return 0 if runner.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
