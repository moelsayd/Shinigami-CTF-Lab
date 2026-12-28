#!/usr/bin/env python3
"""Session service that encrypts with a hash-based stream cipher and a fixed nonce."""
import hashlib
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

KEY = b"svc-stream-key-1"
NONCE = b"fixed-nonce-001"
KNOWN = "session=guest;role=guest"
ADMIN = "admin-token=adm-77f1"


def keystream(length):
    out = b""
    counter = 0
    while len(out) < length:
        out += hashlib.sha256(KEY + NONCE + counter.to_bytes(4, "big")).digest()
        counter += 1
    return out[:length]


def encrypt(text):
    raw = text.encode()
    return bytes(a ^ b for a, b in zip(raw, keystream(len(raw)))).hex()


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, body, code=200, ctype="application/json"):
        raw = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        q = parse_qs(parsed.query)
        if parsed.path == "/nonce":
            return self._send(json.dumps({"nonce": NONCE.decode()}))
        if parsed.path == "/encrypt":
            text = (q.get("text") or [""])[0]
            return self._send(json.dumps({"ct": encrypt(text)}))
        if parsed.path == "/session":
            return self._send(json.dumps({"known_plaintext": KNOWN, "ct": encrypt(KNOWN)}))
        if parsed.path == "/admin-session":
            return self._send(json.dumps({"ct": encrypt(ADMIN)}))
        self._send(json.dumps({"service": "session stream", "endpoints": ["/nonce", "/encrypt", "/session", "/admin-session"]}))


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_WEB", "9611"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
