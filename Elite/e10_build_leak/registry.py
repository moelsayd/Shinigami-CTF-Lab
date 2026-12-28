#!/usr/bin/env python3
"""Internal registry: pull a private image manifest with the CI token."""
import http.server
import json
import os
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14072
FLAG = "@@FLAG@@"
TOKEN = "ci_pat_3f9a12c8"
IMAGES = {
    "deploy-tool": {"tag": "1.4", "manifest": {"layers": 3, "env": ["REGION=eu"]}},
    "corp-billing": {"tag": "2.0", "manifest": {"layers": 5, "env": ["REGION=eu", "BILLING_SECRET=" + FLAG]}},
}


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
        auth = self.headers.get("Authorization", "")
        if not auth.startswith("Bearer ") or auth.split(" ", 1)[1] != TOKEN:
            self.send_error(401, "token required")
            return
        if u.path == "/v2/_catalog":
            self._send(json.dumps({"repositories": sorted(IMAGES)}))
        elif u.path.startswith("/v2/") and u.path.endswith("/manifest"):
            name = u.path.split("/v2/", 1)[1].rsplit("/", 1)[0]
            if name in IMAGES:
                self._send(json.dumps({"name": name, "tag": IMAGES[name]["tag"], "config": IMAGES[name]["manifest"]}))
            else:
                self.send_error(404)
        else:
            self.send_error(404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
