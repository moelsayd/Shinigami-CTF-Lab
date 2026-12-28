#!/usr/bin/env python3
"""Object storage that accepts instance role credentials."""
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

FLAG = "@@FLAG@@"
LIVE_KEY = "ASIA7F3C91D2"
LIVE_TOKEN = "sess-reader-55c1"
REVOKED_KEY = "ASIAADMIN0001"
OBJECTS = {"reports/quarterly.txt": "quarterly numbers attached",
           "reports/flag.txt": "FLAG: %s" % FLAG}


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
        parsed = urlparse(self.path)
        q = parse_qs(parsed.query)
        if parsed.path == "/health":
            return self._send("ok")
        if parsed.path == "/object":
            key = self.headers.get("X-Access-Key", "")
            token = self.headers.get("X-Session-Token", "")
            if key == REVOKED_KEY:
                return self._send("token expired: role credentials revoked", 403)
            if key != LIVE_KEY or token != LIVE_TOKEN:
                return self._send("valid instance credentials required", 403)
            name = (q.get("key") or [""])[0]
            if name not in OBJECTS:
                return self._send("no such object", 404)
            return self._send(OBJECTS[name])
        self._send("storage: GET /object?key=reports/quarterly.txt")


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_API", "9502"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
