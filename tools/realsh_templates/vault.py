#!/usr/bin/env python3
"""Vault service for room56: the only place the flag exists (standard library only).

The flag is never written to disk. The service holds it in memory and answers
GET /flag only for a caller that sends the account token, which it drops into
the service account's home directory.
"""
import http.server
import hmac
import os
import secrets
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else @VAULT_PORT@
ROOM_DIR = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.join(ROOM_DIR, "home", "operator")
FLAG = "@@FLAG@@"
TOKEN = secrets.token_hex(16)

os.makedirs(HOME, exist_ok=True)
with open(os.path.join(HOME, "vault.token"), "w") as fh:
    fh.write(TOKEN + "\n")
with open(os.path.join(ROOM_DIR, "vault.token"), "w") as fh:
    fh.write(TOKEN + "\n")
with open(os.path.join(ROOM_DIR, "vault.url"), "w") as fh:
    fh.write("http://127.0.0.1:%d/flag\n" % PORT)
with open(os.path.join(HOME, "vault.url"), "w") as fh:
    fh.write("http://127.0.0.1:%d/flag\n" % PORT)
for name in ("vault.token", "vault.url"):
    os.chmod(os.path.join(HOME, name), 0o600)


class VaultHandler(http.server.BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def do_GET(self):
        if self.path == "/health":
            self._text(200, "ok")
        elif self.path == "/flag":
            token = self.headers.get("X-Vault-Token", "")
            if not hmac.compare_digest(token, TOKEN):
                self._text(403, "vault token required")
                return
            self._text(200, "FLAG: " + FLAG)
        else:
            self._text(404, "not found")

    def _text(self, code, body):
        self.send_response(code)
        self.send_header("Content-type", "text/plain")
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), VaultHandler)
    print("Vault on %d" % PORT, flush=True)
    server.serve_forever()
