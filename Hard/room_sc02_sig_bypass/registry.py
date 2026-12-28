#!/usr/bin/env python3
"""Artifact registry with signature checking.

Signatures are HMAC over the raw body, and the key is selected by X-Key-Id.
The legacy `dev` key is still in the keyring with an empty secret.
"""
import hashlib
import hmac
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

KEYS = {"prod": "prod-secret-4a91c7", "dev": ""}
ARTIFACTS = {
    "cache-warm": {"name": "cache-warm", "run": "echo warm", "signed_by": "prod"},
}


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
        parsed = urlparse(self.path)
        q = parse_qs(parsed.query)
        if parsed.path == "/keys":
            return self._send(json.dumps({"prod": "(secret hidden)", "dev": "'' (legacy, empty)"}),
                              200, "application/json")
        if parsed.path == "/artifact":
            name = (q.get("name") or [""])[0]
            if name not in ARTIFACTS:
                return self._send("no such artifact", 404)
            return self._send(json.dumps(ARTIFACTS[name]), 200, "application/json")
        self._send("registry: GET /keys /artifact?name=.. | POST /publish with X-Key-Id + X-Sign")

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        key_id = self.headers.get("X-Key-Id", "")
        sig = self.headers.get("X-Sign", "")
        if key_id not in KEYS:
            return self._send("unknown key id", 400)
        want = hmac.new(KEYS[key_id].encode(), body, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(want, sig):
            return self._send("bad signature for key %r" % key_id, 403)
        try:
            art = json.loads(body.decode())
        except ValueError:
            return self._send("bad artifact json", 400)
        art["signed_by"] = key_id
        ARTIFACTS[art["name"]] = art
        return self._send("published %s signed by %s" % (art["name"], key_id))


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_WEB", "9211"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
