"""Run the three Track 8 day 6 prototypes and write one agent log per piece."""
import json
import os
import sys

import pieces

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")


def main():
    os.makedirs(OUT, exist_ok=True)
    results = []
    for fn in (pieces.p16_kuwait_wine, pieces.p17_bahrain_titanic, pieces.p18_monaco_cancer):
        r = fn()
        log = r.pop("log")
        path = log.write(os.path.join(OUT, "agent_log_{}.json".format(r["piece"])))
        r["log_path"] = path
        r["agents_ok"] = log.coverage()
        r["steps"] = len(log.steps)
        results.append(r)
        print(r["piece"], r["country"], r["industry"], "agents", r["agents_ok"], "steps", r["steps"])
        print("  result:", json.dumps(r["result"])[:240])
    json.dump(results, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())