#!/usr/bin/env python3
"""Toy bytecode verifier. Records are four bytes: opcode, a, b, c.

opcode 1 = CHECK  : (input[a] ^ b) must equal c
opcode 2 = ACCEPT : the program succeeded
opcode 3 = REJECT : the program failed
"""
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

FLAG = "@@FLAG@@"
HERE = os.path.dirname(os.path.abspath(__file__))
SESSION = "vm-sess-91ac"


def load():
    with open(os.path.join(HERE, "vm.bin"), "rb") as fh:
        blob = fh.read()
    return [tuple(blob[i:i + 4]) for i in range(0, len(blob) - 3, 4)]


def run(value):
    data = value.encode()
    for op, a, b, c in load():
        if op == 1:
            if a >= len(data) or (data[a] ^ b) != c:
                return False
        elif op == 3:
            return False
    return True


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, body, code=200, ctype="text/plain; charset=utf-8"):
        raw = body if isinstance(body, bytes) else body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        q = parse_qs(parsed.query)
        if parsed.path == "/vm.bin":
            with open(os.path.join(HERE, "vm.bin"), "rb") as fh:
                return self._send(fh.read(), 200, "application/octet-stream")
        if parsed.path == "/verify":
            value = (q.get("input") or [""])[0]
            if run(value):
                return self._send("accepted, session=%s" % SESSION)
            return self._send("rejected", 403)
        self._send("vm verifier: GET /vm.bin | GET /verify?input=..")

    def do_POST(self):
        self.do_GET()


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_WEB", "9411"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
