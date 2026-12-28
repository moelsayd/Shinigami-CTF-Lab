#!/usr/bin/env python3
"""Legacy CI runner: executes the newest artifact as a build step."""
import http.server
import json
import os
import subprocess
import sys
import tempfile
import urllib.request

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14002
STORE = "http://127.0.0.1:14001"
TOKEN = "ci-runner-7d1f4a9c"
LAST = {"build": None}


class H(http.server.BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def _send(self, obj, code=200):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/status":
            self._send({"runner": "legacy-ci", "last_build": LAST["build"], "steps": ["checkout", "postinstall"]})
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/run":
            self.send_error(404)
            return
        if self.headers.get("X-CI-Token", "") != TOKEN:
            self._send({"error": "bad ci token"}, 403)
            return
        # بيجيب آخر artifact من المتجر وينفذه كخطوة بناء
        listing = json.loads(urllib.request.urlopen(STORE + "/artifacts", timeout=5).read())
        if not listing:
            self._send({"error": "no artifacts queued"}, 400)
            return
        art_id = listing[-1]["id"]
        # المحاكي: بنقرا الملف من المتجر عبر واجهة داخلية
        raw = urllib.request.urlopen(STORE + "/raw/" + art_id, timeout=5).read()
        with tempfile.NamedTemporaryFile("wb", suffix=".sh", delete=False) as fh:
            fh.write(raw)
            script = fh.name
        env = dict(os.environ)
        env.setdefault("LAB_FLAG", "@@FLAG@@")
        out = subprocess.run(["sh", script], capture_output=True, text=True, timeout=10, env=env)
        LAST["build"] = art_id
        self._send({"artifact": art_id, "stdout": out.stdout, "stderr": out.stderr, "rc": out.returncode})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
