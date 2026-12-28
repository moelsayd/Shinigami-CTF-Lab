#!/usr/bin/env python3
"""Admin API that accepts the admin session token."""
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

FLAG = "@@FLAG@@"
TOKEN = "adm-77f1"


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
        if self.path.startswith("/admin/flag"):
            if self.headers.get("X-Admin-Token") == TOKEN:
                return self._send("admin console\nFLAG: %s\n" % FLAG)
            return self._send("admin token required", 403)
        self._send("not found", 404)


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_API", "9612"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
