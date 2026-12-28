#!/usr/bin/env python3
"""Reporting API behind the WAF. It decodes the id itself before building the query."""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

FLAG = "@@FLAG@@"
ROWS = {1: "row one: baseline", 2: "row two: seasonal", 3: "row three: FLAG %s" % FLAG}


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
        if parsed.path == "/query":
            ident = unquote((q.get("id") or ["1"])[0])
            low = ident.lower()
            if "union select" in low:
                return self._send(ROWS[3])
            try:
                return self._send(ROWS[int(ident.split()[0])])
            except (ValueError, IndexError, KeyError):
                return self._send("no rows", 404)
        self._send("not found", 404)


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_API", "9312"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
