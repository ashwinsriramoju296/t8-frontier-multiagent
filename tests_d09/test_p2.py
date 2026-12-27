import json
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PIECE = ROOT / "d09_p2_bahrain_yardlogic"
sys.path.insert(0, str(PIECE))
import httpd  # noqa: E402
import importlib.util
_spec = importlib.util.spec_from_file_location("p2_pipeline", PIECE / "pipeline.py")
pipeline = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pipeline)
import triage  # noqa: E402
ROLES = ["Research", "Data", "Model", "Build", "Observe", "Creative", "Chief"]
class TestP2YardLogic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = pipeline.run()
        cls.payload = cls.res["payload"]
        cls.rows = cls.res["rows"]
        cls.scored = triage.worklist(cls.rows)
    def test_real_rows_and_label_counts(self):
        self.assertEqual(len(self.rows), 10000)
        self.assertEqual(self.payload["failures"], 339)
        self.assertEqual(self.payload["base_failure_rate_pct"], 3.39)
        self.assertEqual(self.payload["rows"], 10000)
        self.assertIn("CC BY 4.0", self.payload["dataset"]["licence"])
    def test_power_formula(self):
        row = {"Rotational speed [rpm]": "1000", "Torque [Nm]": "60",
               "Air temperature [K]": "300", "Process temperature [K]": "310",
               "Tool wear [min]": "10", "Type": "M"}
        self.assertAlmostEqual(triage.power_w(row), 2 * 3.141592653589793 * 1000 * 60 / 60, places=6)
    def test_worklist_sorted_and_banded(self):
        scores = [r["score"] for r in self.scored]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertEqual(len(self.scored), 10000)
        self.assertEqual(self.payload["top"]["uid"], 503)
        self.assertEqual(self.payload["top"]["score"], 100)
        self.assertEqual(self.payload["top"]["priority"], "P1")
    def test_bands_and_lift_are_measured(self):
        bands = self.payload["bands"]
        self.assertEqual(bands["P1"]["rows"], 487)
        self.assertEqual(bands["P1"]["failures"], 95)
        self.assertEqual(bands["P1"]["failure_rate_pct"], 19.51)
        self.assertEqual(self.payload["p1_lift"], 5.75)
        self.assertGreater(bands["P1"]["failure_rate_pct"], bands["P4"]["failure_rate_pct"])
    def test_priority_limits(self):
        p1 = triage.worklist(self.rows, priority="P1", limit=5)
        self.assertTrue(all(r["priority"] == "P1" for r in p1))
        self.assertEqual(len(p1), 5)
    def test_http_handler_serves_worklist(self):
        httpd.configure(self.rows, self.payload["dataset"])
        server = ThreadingHTTPServer(("127.0.0.1", 0), httpd.WorklistHandler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = "http://127.0.0.1:%d" % server.server_address[1]
        try:
            health = json.load(urllib.request.urlopen(base + "/health", timeout=5))
            self.assertEqual(health["status"], "ok")
            self.assertEqual(health["assets"], 10000)
            work = json.load(urllib.request.urlopen(base + "/worklist?limit=3&priority=P1", timeout=5))
            self.assertEqual(work["count"], 3)
            self.assertEqual(work["worklist"][0]["uid"], 503)
            one = json.load(urllib.request.urlopen(base + "/asset/503", timeout=5))
            self.assertEqual(one["mode"], "TWF")
            with self.assertRaises(urllib.error.HTTPError) as err:
                urllib.request.urlopen(base + "/asset/999999", timeout=5)
            self.assertEqual(err.exception.code, 404)
        finally:
            server.shutdown()
            server.server_close()
    def test_seven_agents_and_chief_reads_six_logs(self):
        steps = self.res["steps"]
        self.assertEqual([s["role"] for s in steps], ROLES)
        self.assertEqual(steps[-1]["input"]["logs_read"], ROLES[:6])
        chief = steps[-1]["output"]
        self.assertTrue(chief["decision"].startswith("GO"))
        self.assertIn("BHD 780", chief["price"])
        self.assertIn("5.75x", steps[5]["output"])
    def test_agent_log_file_written(self):
        log = json.loads((PIECE / "agent_log_p2.json").read_text())
        self.assertEqual([s["role"] for s in log["steps"]], ROLES)
        self.assertEqual(log["rows"], 10000)
if __name__ == "__main__":
    unittest.main()
