#!/usr/bin/env python3
"""The retired portal: still running, still only answering its old name."""
import http.server
import os
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14042
FLAG = "@@FLAG@@"
WANTED = {"old-portal.corp.internal", "retired-portal.corp.internal"}


class H(http.server.BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def do_GET(self):
        host = (self.headers.get("Host") or "").split(":")[0]
        if host not in WANTED:
            self.send_error(404, "no site here")
            return
        body = ("<h1>Retired Portal</h1><p>read-only legacy export</p>"
                "<pre>export-key: " + FLAG + "</pre>").encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
