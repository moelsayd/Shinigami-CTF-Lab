#!/usr/bin/env python3
"""Appendix service: the token from the shadow session opens it."""
import http.server
import os
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14132
FLAG = "@@FLAG@@"
TOKEN = "brd-4f21"


class H(http.server.BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        tok = urllib.parse.parse_qs(u.query).get("token", [""])[0]
        if u.path != "/appendix":
            self.send_error(404)
            return
        if tok != TOKEN:
            self.send_error(403, "bad token")
            return
        body = ("board appendix - restricted\nresolution: the reserve key is " + FLAG + "\n").encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
