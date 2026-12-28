#!/usr/bin/env python3
"""Instance metadata service (IMDSv1: no token required)."""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROLES = {
    "reports-reader": {"AccessKeyId": "ASIA7F3C91D2", "SecretAccessKey": "s3cr3t-reader-88af",
                       "Token": "sess-reader-55c1", "Expiration": "2026-12-31T00:00:00Z"},
    "admin-role": {"AccessKeyId": "ASIAADMIN0001", "SecretAccessKey": "revoked-admin-0000",
                   "Token": "sess-admin-revoked", "Expiration": "2024-01-01T00:00:00Z"},
}
LISTING = "reports-reader\nadmin-role"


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
        if self.path.rstrip("/") == "/latest/meta-data/iam/security-credentials":
            return self._send(LISTING)
        if self.path.startswith("/latest/meta-data/iam/security-credentials/"):
            role = self.path.rsplit("/", 1)[-1]
            if role not in ROLES:
                return self._send("no such role", 404)
            return self._send(json.dumps(ROLES[role]), 200, "application/json")
        if self.path.rstrip("/") == "/latest/meta-data":
            return self._send("iam/\ninstance-id/\nplacement/")
        self._send("metadata: /latest/meta-data/iam/security-credentials/<role>")


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_WEB", "9501"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
