#!/usr/bin/env python3
"""The host behind the expired certificate: still serving, still trusting the old name."""
import http.server
import os
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14112
FLAG = "@@FLAG@@"
NAMES = {"legacy-admin.corp.internal", "admin.corp.internal"}


class H(http.server.BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def do_GET(self):
        host = (self.headers.get("Host") or "").split(":")[0]
        if host not in NAMES:
            self.send_error(404, "no vhost")
            return
        body = ("<h1>legacy admin</h1><p>pre-migration console</p>"
                "<pre>session-secret: " + FLAG + "</pre>").encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
