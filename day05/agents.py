"""Seven agent roles for Track 8, each step written to an agent log.

Roles: research, data, model, build, observe, creative, chief.
A piece runs the roles in order. Every step records role, action, output and
status so the log is an audit trail, not a story.
"""
import json
import os

ROLES = ["research", "data", "model", "build", "observe", "creative", "chief"]


class AgentRun:
    def __init__(self, piece_id, title):
        self.piece_id = piece_id
        self.title = title
        self.steps = []
        self.state = {}

    def step(self, role, action, output, status="ok", note=None):
        if role not in ROLES:
            raise ValueError(f"unknown role {role}")
        entry = {"piece": self.piece_id, "role": role, "action": action,
                 "output": output, "status": status}
        if note:
            entry["note"] = note
        self.steps.append(entry)
        return output

    def fail(self, role, action, why):
        return self.step(role, action, why, status="blocked")

    def coverage(self):
        seen = [s["role"] for s in self.steps if s["status"] == "ok"]
        return len(set(seen))

    def write(self, path):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w") as f:
            json.dump({"piece": self.piece_id, "title": self.title,
                       "agents_ok": self.coverage(), "steps": self.steps}, f, indent=1)
        return path

    def require_seven(self):
        ok = [s["role"] for s in self.steps if s["status"] == "ok"]
        missing = [r for r in ROLES if r not in ok]
        if missing:
            raise RuntimeError(f"{self.piece_id} missing agent steps: {missing}")
        return True
