#!/usr/bin/env python3
"""Ops vault: hands the deploy secret to the bot token."""
import http.server
import os
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14012
FLAG = "@@FLAG@@"
TOKEN = "OPS-7f29c1e4ab0"


class H(http.server.BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(u.query)
        if u.path != "/secret":
            self.send_error(404)
            return
        if qs.get("token", [""])[0] != TOKEN:
            self.send_error(403, "bad token")
            return
        data = FLAG.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
