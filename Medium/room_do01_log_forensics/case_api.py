#!/usr/bin/env python3
"""Case system: closes an incident only with the right source IP and its token."""
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

FLAG = "@@FLAG@@"
ATTACKER_IP = "45.13.9.77"
ATTACKER_TOKEN = "ops-tok-51bd08"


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
        parsed = urlparse(self.path)
        q = parse_qs(parsed.query)
        if parsed.path == "/health":
            return self._send("ok")
        if parsed.path == "/case/close":
            ip = (q.get("ip") or [""])[0]
            tok = (q.get("token") or [""])[0]
            if ip != ATTACKER_IP:
                return self._send("that address has no incident tied to it", 400)
            if tok != ATTACKER_TOKEN:
                return self._send("token does not belong to that session", 400)
            return self._send("case closed\nFLAG: %s\n" % FLAG)
        self._send("case system: GET /case/close?ip=..&token=..")


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_API", "9302"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
