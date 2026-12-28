#!/usr/bin/env python3
"""Instance metadata: trusts any caller that presents a project key pair."""
import http.server
import json
import os
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14102
FLAG = "@@FLAG@@"
PAIRS = {("AKIA-CORP-7Q2X", "corp-secret-91ab77"): "deploy"}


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
        qs = urllib.parse.parse_qs(u.query)
        key = qs.get("key", [""])[0]
        secret = qs.get("secret", [""])[0]
        if u.path != "/v1/instance/secret":
            self.send_error(404)
            return
        if PAIRS.get((key, secret)) != "deploy":
            self._send(json.dumps({"error": "unknown key pair"}), "application/json", 403)
            return
        self._send(json.dumps({"role": "deploy", "instance_secret": FLAG}))

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
