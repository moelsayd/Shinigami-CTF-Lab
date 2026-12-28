#!/usr/bin/env python3
"""BlackGlass: one service, one page, and a vhost the index does not mention."""
import http.server
import json
import os
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14121
FLAG = "@@FLAG@@"
INDEX = """<html><head><title>BlackGlass</title></head><body><h1>BlackGlass</h1>
<p>nothing to see here</p><!-- build: internal 2023-08 --></body></html>"""


class H(http.server.BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def _send(self, body, ctype="text/html", code=200):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        host = (self.headers.get("Host") or "").split(":")[0]
        if u.path == "/" and host in ("", "127.0.0.1", "localhost"):
            self._send(INDEX)
        elif u.path == "/_status":
            self._send(json.dumps({"app": "blackglass", "vhosts": ["glass-admin.internal"], "auth": "X-Admin-Key"}), "application/json")
        elif host == "glass-admin.internal" and u.path == "/admin":
            key = self.headers.get("X-Admin-Key", "")
            if key != "bg-77c1":
                self._send("missing key", "text/plain", 403)
                return
            self._send("<h1>glass admin</h1><pre>board-token: " + FLAG + "</pre>")
        else:
            self.send_error(404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
