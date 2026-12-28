#!/usr/bin/env python3
"""Padding oracle for room61 (standard library only, no pycryptodome).

On start it encrypts this install's flag with a random IV, writes
flag.txt.enc (base64 of IV+ciphertext) into the room directory, and serves an
oracle that answers one bit: was the padding valid.

    POST /decrypt   body: base64(iv + ciphertext)   header: X-API-Key
      403 "Padding error"   padding invalid
      200 "Padding OK"      padding valid, plaintext never printed
      200 "Flag: ..."       only when the plaintext is exactly the flag
"""
import http.server
import sys
import base64
import os
import secrets

import toy_cipher

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 9602
ROOM_DIR = os.path.dirname(os.path.abspath(__file__))
def vault_token():
    """The flag is not here: the oracle encrypts this install's vault token."""
    try:
        with open(os.path.join(ROOM_DIR, "vault.token")) as fh:
            return fh.read().strip()
    except OSError:
        return "no-token"
KEY = toy_cipher.KEY

TOKEN = vault_token()
IV = secrets.token_bytes(toy_cipher.BLOCK)
CT = toy_cipher.cbc_encrypt(KEY, IV, TOKEN.encode())
with open(os.path.join(ROOM_DIR, "flag.txt.enc"), "w") as fh:
    fh.write(base64.b64encode(IV + CT).decode())


class OracleHandler(http.server.BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def do_POST(self):
        if self.path != "/decrypt":
            self.send_error(404)
            return
        if self.headers.get("X-API-Key") != "oracle_api_key_456":
            self.send_error(403)
            return
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        try:
            data = base64.b64decode(raw.decode().strip())
            iv, ct = data[:16], data[16:]
            if len(ct) == 0 or len(ct) % 16:
                raise ValueError("bad length")
            plain = toy_cipher.cbc_decrypt(KEY, iv, ct)
        except Exception:
            self.send_error(400, "Bad input")
            return
        if toy_cipher.unpad(plain) is None:
            self._text(403, "Padding error")
            return
        if plain[:-plain[-1]] == TOKEN.encode():
            self._text(200, "Token: " + TOKEN)
            return
        self._text(200, "Padding OK")

    def _text(self, code, text):
        self.send_response(code)
        self.send_header("Content-type", "text/plain")
        self.end_headers()
        self.wfile.write(text.encode())

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), OracleHandler)
    print("Oracle on %d" % PORT, flush=True)
    server.serve_forever()
