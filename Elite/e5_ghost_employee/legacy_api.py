#!/usr/bin/env python3
"""Legacy reporting API: still trusts the keys it was given in 2024."""
import http.server
import json
import os
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14022
FLAG = "@@FLAG@@"
KEYS = {
    "lgk_omar_8f21c7d4e0": {"user": "omar", "role": "admin", "state": "live"},
    "lgk_hany_4b7e9c1a22": {"user": "hany", "role": "sre", "state": "revoked"},
}
INDEX = """<html><head><title>Legacy Reporting API</title></head><body>
<h1>Legacy Reporting API v1</h1><p>Send X-API-Key. Endpoints: /whoami, /export</p></body></html>"""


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
        key = self.headers.get("X-API-Key", "")
        rec = KEYS.get(key)
        if u.path == "/":
            self._send(INDEX, "text/html")
            return
        if not rec or rec["state"] != "live":
            self._send(json.dumps({"error": "invalid or revoked key"}), "application/json", 403)
            return
        if u.path == "/whoami":
            self._send(json.dumps({"user": rec["user"], "role": rec["role"]}))
        elif u.path == "/export":
            if rec["role"] != "admin":
                self._send(json.dumps({"error": "admin only"}), "application/json", 403)
                return
            self._send(FLAG, "text/plain")
        else:
            self.send_error(404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
