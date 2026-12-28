#!/usr/bin/env python3
"""Build runner: resolves dependencies through the proxy and runs their install hooks."""
import json
import os
import subprocess
import sys
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
REGISTRY = "http://127.0.0.1:@@PORT_WEB@@"


def resolve(name):
    with urllib.request.urlopen(REGISTRY + "/resolve?name=" + name, timeout=10) as r:
        return json.loads(r.read().decode())


def build(deps):
    log = []
    for dep in deps:
        meta = resolve(dep)
        log.append("resolved %s %s from %s" % (dep, meta["version"], meta["source"]))
        out = subprocess.run(meta.get("install", "true"), shell=True, cwd=HERE,
                             capture_output=True, text=True, timeout=20)
        log.append((out.stdout + out.stderr).strip())
    return "\n".join(log)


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
        self._send("build runner: POST /build deps=internal-utils")

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode("utf-8", "replace")
        form = parse_qs(raw)
        deps = [d for d in (form.get("deps") or ["internal-utils"])[0].split(",") if d]
        self._send(build(deps))


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_API", "9202"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
