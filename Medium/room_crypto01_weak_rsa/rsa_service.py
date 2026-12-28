#!/usr/bin/env python3
"""Licence service that "encrypts" a token with textbook RSA and e=3."""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

P = 1237351233474582766330500290073547912821907169707347782290787
Q = 1523274888614899612290180896606434503632969747349635410463087
N = P * Q
E = 3
TOKEN = b"rsa-tok-51cd"
M = int.from_bytes(TOKEN, "big")
C = pow(M, E, N)


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, body, code=200, ctype="text/plain; charset=utf-8"):
        raw = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path.startswith("/pubkey"):
            return self._send(json.dumps({"n": N, "e": E}), 200, "application/json")
        if self.path.startswith("/token"):
            return self._send(json.dumps({"ciphertext": C}), 200, "application/json")
        self._send("licence service: GET /pubkey | GET /token")


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_WEB", "9601"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
