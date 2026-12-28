#!/usr/bin/env python3
"""Operator auth. Honeytoken use raises an alert and burns the session."""
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

FLAG = "@@FLAG@@"
CREDS = {"ops.deploy": "deploy-9c31", "ops.legacy": "legacy-4471"}
HONEY = {"svc_backup": "backup-77ab", "ops.audit": "audit-1f88", "svc_metrics": "metrics-6d20"}
SESSION = "sess-ops-3ab7"


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, body, code=200):
        raw = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/health":
            return self._send("ok")
        if self.path.startswith("/admin/flag"):
            if self.headers.get("X-Session") == SESSION:
                return self._send("operator console\nFLAG: %s\n" % FLAG)
            return self._send("session required", 403)
        self._send("auth: POST /login user=..&pass=..")

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode("utf-8", "replace")
        form = parse_qs(raw)
        user = (form.get("user") or [""])[0]
        pwd = (form.get("pass") or [""])[0]
        if user in HONEY and HONEY[user] == pwd:
            return self._send("alert raised: honeytoken credential used, session burned", 403)
        if CREDS.get(user) == pwd:
            return self._send("session=%s" % SESSION)
        self._send("invalid credentials", 401)


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_API", "9322"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
