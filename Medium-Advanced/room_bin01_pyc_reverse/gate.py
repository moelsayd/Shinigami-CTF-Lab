#!/usr/bin/env python3
"""License gate: loads its checker from a compiled module and serves the blob for review."""
import importlib.machinery
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
loader = importlib.machinery.SourcelessFileLoader("license_mod", os.path.join(HERE, "license_mod.bin"))
mod = loader.load_module()
SESSION = "gate-sess-58fa"


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, body, code=200, ctype="text/plain; charset=utf-8"):
        if isinstance(body, bytes):
            raw = body
        else:
            raw = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        q = parse_qs(parsed.query)
        if parsed.path == "/static/license.bin":
            with open(os.path.join(HERE, "license_mod.bin"), "rb") as fh:
                return self._send(fh.read(), 200, "application/octet-stream")
        if parsed.path == "/license":
            key = (q.get("key") or [""])[0]
            if mod.check(key):
                return self._send("license accepted, session=%s" % SESSION)
            return self._send("license rejected", 403)
        self._send("license gate: GET /static/license.bin | GET /license?key=..")

    def do_POST(self):
        self.do_GET()


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_WEB", "9401"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
