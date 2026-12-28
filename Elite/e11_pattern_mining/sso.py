#!/usr/bin/env python3
"""SSO: one valid combo out of the pattern x password cross product."""
import http.server
import json
import os
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14082
FLAG = "@@FLAG@@"
ACCOUNTS = {"hany.samir": "Platform#1", "salma.fahmy": "Summer2023!"}
SESSIONS = set()


class H(http.server.BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def _send(self, body, ctype="application/json", code=200):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path != "/login":
            self.send_error(404)
            return
        body = self.rfile.read(int(self.headers.get("Content-Length", 0) or 0)).decode()
        data = urllib.parse.parse_qs(body)
        user = data.get("username", [""])[0]
        pwd = data.get("password", [""])[0]
        if ACCOUNTS.get(user) == pwd:
            sid = "sess-" + user.replace(".", "")
            SESSIONS.add(sid)
            self._send(json.dumps({"ok": True, "session": sid, "role": "sre" if user.startswith("hany") else "staff"}))
        else:
            self._send(json.dumps({"ok": False}), "application/json", 403)

    def do_GET(self):
        if self.path.startswith("/admin/flag"):
            sid = (self.headers.get("X-Session") or "")
            if sid == "sess-hanysamir":
                self._send(FLAG, "text/plain")
            else:
                self._send(json.dumps({"error": "sre only"}), "application/json", 403)
        elif self.path == "/":
            self._send("<h1>SSO</h1>", "text/html")
        else:
            self.send_error(404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
