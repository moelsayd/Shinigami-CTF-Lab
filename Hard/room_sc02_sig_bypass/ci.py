#!/usr/bin/env python3
"""CI runner: pulls an artifact from the registry and runs its step."""
import json
import os
import subprocess
import sys
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
REGISTRY = "http://127.0.0.1:@@PORT_WEB@@"


def run(name):
    with urllib.request.urlopen(REGISTRY + "/artifact?name=" + name, timeout=10) as r:
        art = json.loads(r.read().decode())
    out = subprocess.run(art.get("run", "true"), shell=True, cwd=HERE,
                         capture_output=True, text=True, timeout=20)
    return "artifact %s signed_by=%s\n%s" % (name, art.get("signed_by"), (out.stdout + out.stderr).strip())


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
        self._send("ci runner: POST /run name=cache-warm")

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode("utf-8", "replace")
        name = (parse_qs(raw).get("name") or ["cache-warm"])[0]
        try:
            self._send(run(name))
        except Exception as exc:  # noqa: BLE001 - the runner reports what failed
            self._send("run failed: %s" % exc, 500)


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_API", "9212"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
