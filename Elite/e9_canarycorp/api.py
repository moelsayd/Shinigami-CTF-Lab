#!/usr/bin/env python3
"""The real deploy API: canaries are wired to the alarm, the live key is not."""
import http.server
import json
import os
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14062
FLAG = "@@FLAG@@"
LIVE = "sk_live_4d7c19"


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
        key = self.headers.get("X-Api-Key", "") or urllib.parse.parse_qs(u.query).get("key", [""])[0]
        if u.path != "/deploy/secret":
            self.send_error(404)
            return
        if key.startswith("sk_canary"):
            self._send(json.dumps({"error": "canary tripped", "alerted": True}), "application/json", 403)
            return
        if key != LIVE:
            self._send(json.dumps({"error": "unknown key"}), "application/json", 403)
            return
        self._send(json.dumps({"deploy_secret": FLAG}))

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
