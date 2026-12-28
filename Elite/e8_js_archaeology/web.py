#!/usr/bin/env python3
"""Marketing site: the bundle ships more than the page needs."""
import http.server
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14051
INDEX = """<html><head><title>Corp Marketing</title><script src="/static/app.js"></script></head>
<body><h1>Corp</h1><p>we build things</p></body></html>"""
APP_JS = """// build 2024-11-02
const API = "/api/v2/leads";
const LEGACY = {
  base: "/legacy/report",
  key: "sk_live_7c31b9d2",     // TODO: move to env
  revoked: "sk_live_0000dead", // old one, do not use
};
function track() { /* analytics */ }
track();
"""


class H(http.server.BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def _send(self, body, ctype, code=200):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self._send(INDEX, "text/html")
        elif self.path == "/static/app.js":
            self._send(APP_JS, "application/javascript")
        elif self.path == "/api/v2/leads":
            self._send('{"leads": 0}', "application/json")
        else:
            self.send_error(404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
