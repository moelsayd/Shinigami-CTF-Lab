#!/usr/bin/env python3
"""Lockfile service. Pull requests may rewrite it; git sources carry no integrity."""
import hashlib
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

PKGS = {"telemetry": "telemetry-1.2.0 payload"}
REPOS = {"http-lite": "echo http-lite linked"}
LOCK = {"deps": [
    {"name": "telemetry", "source": "registry", "version": "1.2.0",
     "integrity": "sha256:" + hashlib.sha256(PKGS["telemetry"].encode()).hexdigest()},
    {"name": "http-lite", "source": "git", "url": "/repo/http-lite"},
]}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, body, code=200, ctype="application/json"):
        raw = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        q = parse_qs(parsed.query)
        if parsed.path == "/lock":
            return self._send(json.dumps(LOCK))
        if parsed.path == "/pkg":
            name = (q.get("name") or [""])[0]
            if name not in PKGS:
                return self._send(json.dumps({"error": "missing"}), 404)
            return self._send(json.dumps({"name": name, "payload": PKGS[name]}))
        if parsed.path.startswith("/repo/"):
            name = parsed.path.rsplit("/", 1)[-1]
            if name not in REPOS:
                return self._send(json.dumps({"error": "no such repo"}), 404)
            return self._send(json.dumps({"name": name, "postinstall": REPOS[name]}))
        self._send(json.dumps({"service": "lockfile", "endpoints": ["/lock", "/pkg", "/repo/<name>"]}))

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode("utf-8", "replace")
        if self.path.startswith("/lock"):
            global LOCK
            try:
                LOCK = json.loads(raw)
            except ValueError:
                return self._send(json.dumps({"error": "bad json"}), 400)
            return self._send(json.dumps({"updated": True, "deps": len(LOCK.get("deps", []))}))
        if self.path.startswith("/repo"):
            form = parse_qs(raw)
            name = (form.get("name") or [""])[0]
            REPOS[name] = (form.get("postinstall") or ["true"])[0]
            return self._send(json.dumps({"registered": name}))
        self._send(json.dumps({"error": "not found"}), 404)


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_WEB", "9221"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
