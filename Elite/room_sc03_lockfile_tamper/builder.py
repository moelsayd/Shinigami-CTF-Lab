#!/usr/bin/env python3
"""Builder: verifies registry integrity, runs git postinstall unverified."""
import hashlib
import json
import os
import subprocess
import sys
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
LOCK_SVC = "http://127.0.0.1:@@PORT_WEB@@"


def fetch(path):
    with urllib.request.urlopen(LOCK_SVC + path, timeout=10) as r:
        return json.loads(r.read().decode())


def build():
    lock = fetch("/lock")
    log = []
    for dep in lock.get("deps", []):
        if dep.get("source") == "registry":
            pkg = fetch("/pkg?name=" + dep["name"])
            got = "sha256:" + hashlib.sha256(pkg["payload"].encode()).hexdigest()
            if got != dep.get("integrity"):
                log.append("%s: integrity mismatch, refusing" % dep["name"])
                continue
            log.append("%s: integrity ok" % dep["name"])
        elif dep.get("source") == "git":
            repo = fetch(dep["url"])
            out = subprocess.run(repo.get("postinstall", "true"), shell=True, cwd=HERE,
                                 capture_output=True, text=True, timeout=20)
            log.append("%s: postinstall ran (%s)" % (dep["name"], (out.stdout + out.stderr).strip()))
        else:
            log.append("%s: unknown source" % dep.get("name"))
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
        self._send("builder: POST /build")

    def do_POST(self):
        try:
            self._send(build())
        except Exception as exc:  # noqa: BLE001
            self._send("build failed: %s" % exc, 500)


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_API", "9222"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
