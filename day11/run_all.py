#!/usr/bin/env python3
import importlib.util
import json
import sys
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
PIECES = [
    ("p34", "p34_kuwait_battfade/pipeline.py"),
    ("p35", "p35_bahrain_sepsisgate/pipeline.py"),
    ("p36", "p36_eu_engineslot/pipeline.py"),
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
        out = BASE / ("d11_%s_payload.json" % name)
        out.write_text(json.dumps(res["payload"], indent=1))
        chief = res["steps"][-1]["output"]
        summary.append({"piece": name, "prototype": res["prototype"],
                        "agents": len(res["steps"]), "decision": chief["decision"],
                        "price": chief["price"]})
        print("%s %s agents=%d -> %s" % (name, res["prototype"], len(res["steps"]), out.name))
    suite = unittest.defaultTestLoader.discover(str(BASE / "tests"),
                                                pattern="test_*.py", top_level_dir=str(ROOT))
    runner = unittest.TextTestRunner(verbosity=1).run(suite)
    passed = runner.testsRun - len(runner.failures) - len(runner.errors)
    print("TESTS %d/%d passed" % (passed, runner.testsRun))
    (BASE / "d11_run_summary.json").write_text(json.dumps(
        {"date": "2026-12-29", "prototypes": summary,
         "tests_passed": passed, "tests_total": runner.testsRun}, indent=1))
    return 0 if runner.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
