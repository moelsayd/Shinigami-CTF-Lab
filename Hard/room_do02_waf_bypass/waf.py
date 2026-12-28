#!/usr/bin/env python3
"""Edge WAF: decodes the query once, blocks SQL keywords, then forwards the raw query."""
import os
import sys
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

BLOCK = ("union", "select", " or ", "--", "/*", "sleep(")
UPSTREAM = "http://127.0.0.1:@@PORT_API@@"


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
        if not parsed.path.startswith("/api"):
            return self._send("edge: GET /api?id=1")
        raw_q = parsed.query.split("id=", 1)[-1] if "id=" in parsed.query else ""
        seen = unquote(raw_q).lower()
        if any(word in seen for word in BLOCK):
            return self._send("blocked by waf: forbidden query pattern", 403)
        # the raw (still encoded) value is forwarded upstream
        with urllib.request.urlopen(UPSTREAM + "/query?id=" + raw_q, timeout=10) as r:
            self._send(r.read().decode())


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_WEB", "9311"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
