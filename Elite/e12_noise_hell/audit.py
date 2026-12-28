#!/usr/bin/env python3
"""Audit service: the token in the search index is the only door."""
import http.server
import json
import os
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14092
FLAG = "@@FLAG@@"
TOKENS = {"tok-8c41f2": "live", "tok-0000dead": "revoked"}


class H(http.server.BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def _send(self, body, ctype="application/json", code=200):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        tok = urllib.parse.parse_qs(u.query).get("token", [""])[0]
        if u.path != "/audit":
            self.send_error(404)
            return
        state = TOKENS.get(tok)
        if state != "live":
            self._send(json.dumps({"error": "token %s" % (state or "unknown")}), "application/json", 403)
            return
        self._send(json.dumps({"entries": ["export completed", "owner=platform", "secret=" + FLAG]}))

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
