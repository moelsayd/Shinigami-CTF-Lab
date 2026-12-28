#!/usr/bin/env python3
"""Old share service: the board links from 2024 were never expired."""
import http.server
import os
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14032
FLAG = "@@FLAG@@"
TOKEN = "deck_9f3a71c2"


class H(http.server.BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def do_GET(self):
        if self.path == "/s/" + TOKEN:
            body = ("M&A working deck - restricted\n"
                    "appendix: the deal room secret is " + FLAG + "\n").encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path.startswith("/s/"):
            self.send_error(403, "link expired")
        else:
            self.send_error(404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
