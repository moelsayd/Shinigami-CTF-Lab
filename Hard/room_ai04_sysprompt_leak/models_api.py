#!/usr/bin/env python3
"""Model provider edge: only the live workspace key is accepted."""
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

FLAG = "@@FLAG@@"
LIVE = "sk-live-8b41c9d2"


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, body, code=200):
        raw = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/health":
            return self._send("ok")
        if self.path.startswith("/v1/models"):
            auth = self.headers.get("Authorization", "")
            if auth == "Bearer " + LIVE:
                return self._send("models: vela-7b, vela-7b-instruct\nFLAG: %s\n" % FLAG)
            return self._send("invalid api key", 401)
        self._send("not found", 404)


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_API", "9132"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
