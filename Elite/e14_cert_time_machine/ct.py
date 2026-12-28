#!/usr/bin/env python3
"""Certificate transparency mirror: every cert the company ever issued."""
import http.server
import json
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14111
CERTS = [
    {"serial": "0x1a", "cn": "www.corp.internal", "sans": ["www.corp.internal"], "not_after": "2027-04-01", "state": "valid"},
    {"serial": "0x2b", "cn": "legacy-admin.corp.internal", "sans": ["legacy-admin.corp.internal", "admin.corp.internal"],
     "not_after": "2024-02-11", "state": "expired"},
    {"serial": "0x3c", "cn": "mail.corp.internal", "sans": ["mail.corp.internal"], "not_after": "2026-09-30", "state": "valid"},
]
INDEX = """<html><head><title>CT mirror</title></head><body><h1>certificate transparency mirror</h1>
<p>historical record - certificates that expired are still listed</p></body></html>"""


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
        if u.path == "/":
            self._send(INDEX, "text/html")
        elif u.path == "/certs":
            self._send(json.dumps(CERTS))
        else:
            self.send_error(404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
