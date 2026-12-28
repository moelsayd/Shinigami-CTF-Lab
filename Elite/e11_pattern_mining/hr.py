#!/usr/bin/env python3
"""Org chart and the leaked password list from an old breach."""
import http.server
import json
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14081
STAFF = [
    {"name": "Salma Fahmy", "dept": "platform", "joined": "2021"},
    {"name": "Omar Rashad", "dept": "platform", "joined": "2019"},
    {"name": "Nour Adel", "dept": "finance", "joined": "2022"},
    {"name": "Hany Samir", "dept": "sre", "joined": "2020"},
]
PASSWORDS = ["Summer2023!", "corp123", "Platform#1", "changeme", "Welcome2022!"]
INDEX = """<html><head><title>Org</title></head><body><h1>Org chart</h1>
<p>username convention: first.last</p><ul>%s</ul></body></html>"""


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

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/":
            items = "".join("<li>%s - %s</li>" % (s["name"], s["dept"]) for s in STAFF)
            self._send(INDEX % items, "text/html")
        elif u.path == "/api/staff":
            self._send(json.dumps(STAFF))
        elif u.path == "/api/breach":
            self._send(json.dumps({"source": "old forum dump 2022", "passwords": PASSWORDS}))
        else:
            self.send_error(404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
