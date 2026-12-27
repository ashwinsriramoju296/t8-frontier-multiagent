"""Small stdlib HTTP handler that exposes the AI4I triage worklist.

GET /health                      -> {"status": "ok", "assets": n}
GET /worklist?limit=20&priority=P1
GET /asset/<udi>                 -> one triaged asset or 404
"""
import json
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

import triage

STATE = {"rows": [], "scored": [], "dataset": {}}


def configure(rows, dataset):
    STATE["rows"] = rows
    STATE["scored"] = triage.worklist(rows)
    STATE["dataset"] = dataset


class WorklistHandler(BaseHTTPRequestHandler):
    server_version = "yardlogic/1.0"

    def _send(self, code, body):
        raw = json.dumps(body, indent=1).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):  # noqa: N802 - stdlib hook name
        url = urlparse(self.path)
        if url.path == "/health":
            return self._send(200, {"status": "ok", "assets": len(STATE["rows"]),
                                    "dataset": STATE["dataset"]})
        if url.path == "/worklist":
            q = parse_qs(url.query)
            limit = int(q.get("limit", ["20"])[0])
            priority = q.get("priority", [None])[0]
            rows = triage.worklist(STATE["rows"], limit=limit, priority=priority)
            return self._send(200, {"count": len(rows), "worklist": rows})
        if url.path.startswith("/asset/"):
            try:
                uid = int(url.path.rsplit("/", 1)[1])
            except ValueError:
                return self._send(400, {"error": "asset id must be an integer"})
            for r in STATE["scored"]:
                if r["uid"] == uid:
                    return self._send(200, r)
            return self._send(404, {"error": "asset %d not in worklist" % uid})
        return self._send(404, {"error": "unknown path", "paths": ["/health", "/worklist", "/asset/<udi>"]})

    def log_message(self, fmt, *args):  # keep test output clean
        return
