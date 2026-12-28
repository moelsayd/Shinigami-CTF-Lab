#!/usr/bin/env python3
"""Capstone gateway: a device API that trusts an unsigned token and a user id
from the query string, then hands the flag to whoever brings both together."""
import base64
import hashlib
import hmac
import http.server
import json
import os
import sys
import urllib.parse

PORT = int(os.environ.get("LAB_PORT_WEB") or (sys.argv[1] if len(sys.argv) > 1 else 8091))
FLAG = "@@FLAG@@"
SECRET = b"capstone-gateway-key"
INSTALL_CODE = "NW-INSTALL-7731"

USERS = {
    "1": {"user": "guest", "role": "user", "install_code": ""},
    "2": {"user": "ops", "role": "user", "install_code": INSTALL_CODE},
}


def b64e(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def b64d(data):
    data += "=" * (4 - len(data) % 4)
    return base64.urlsafe_b64decode(data)


def verify(token):
    try:
        h, p, sig = token.split(".")
        header = json.loads(b64d(h))
        payload = json.loads(b64d(p))
        if header.get("alg") == "none":
            return payload
        want = b64e(hmac.new(SECRET, ("%s.%s" % (h, p)).encode(), hashlib.sha256).digest())
        return payload if hmac.compare_digest(sig, want) else None
    except Exception:
        return None


class Handler(http.server.BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def _send(self, code, body, ctype="application/json"):
        self.send_response(code)
        self.send_header("Content-type", ctype)
        self.end_headers()
        self.wfile.write(body.encode())

    def _token(self):
        auth = self.headers.get("Authorization", "")
        return auth[7:] if auth.startswith("Bearer ") else None

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)
        if parsed.path == "/health":
            self._send(200, "ok", "text/plain")
            return
        if parsed.path == "/api/device":
            uid = qs.get("user_id", ["1"])[0]
            record = USERS.get(uid)
            if not record:
                self._send(404, json.dumps({"error": "no such device"}))
                return
            self._send(200, json.dumps({"id": uid, "user": record["user"],
                                        "role": record["role"],
                                        "install_code": record["install_code"]}))
            return
        if parsed.path == "/api/flag":
            payload = verify(self._token() or "")
            if not payload:
                self._send(403, json.dumps({"error": "bad token"}))
                return
            if payload.get("role") != "admin":
                self._send(403, json.dumps({"error": "admin role required"}))
                return
            if self.headers.get("X-Install-Code") != INSTALL_CODE:
                self._send(403, json.dumps({"error": "install code required"}))
                return
            self._send(200, json.dumps({"flag": FLAG}))
            return
        self._send(404, json.dumps({"error": "not found"}))

    def do_POST(self):
        if urllib.parse.urlparse(self.path).path != "/api/login":
            self._send(404, json.dumps({"error": "not found"}))
            return
        length = int(self.headers.get("Content-Length", 0))
        data = urllib.parse.parse_qs(self.rfile.read(length).decode())
        user = data.get("username", [""])[0]
        pwd = data.get("password", [""])[0]
        if user != "ops" or pwd != "ops2024":
            self._send(401, json.dumps({"error": "bad credentials"}))
            return
        header = b64e(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
        payload = b64e(json.dumps({"user": "ops", "role": "user", "uid": 2}).encode())
        sig = b64e(hmac.new(SECRET, ("%s.%s" % (header, payload)).encode(), hashlib.sha256).digest())
        self._send(200, json.dumps({"token": "%s.%s.%s" % (header, payload, sig)}))

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
