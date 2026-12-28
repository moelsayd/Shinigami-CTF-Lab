#!/usr/bin/env python3
"""Package registry proxy: internal namespace first, public mirror as fallback.

The proxy picks whichever candidate has the higher version, and it does not
care which namespace the winner came from.
"""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

FLAG = "@@FLAG@@"
DEPLOY_TOKEN = "deploy-7a2c55"
INTERNAL = {
    "internal-utils": {"version": "1.4.0", "install": "echo internal-utils ok"},
    "billing-sdk": {"version": "2.1.0", "install": "echo billing-sdk ok"},
}
PUBLIC = {
    "requests": {"version": "2.31.0", "install": "echo requests ok"},
}
INDEX = ("<h1>corp registry</h1><p>GET /resolve?name=.. | POST /publish name=..&version=..&install=.."
         " | GET /admin/flag with X-Deploy-Token</p>")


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
        if parsed.path == "/":
            return self._send(INDEX, 200, "text/html; charset=utf-8")
        if parsed.path == "/resolve":
            name = (q.get("name") or [""])[0]
            cands = []
            if name in INTERNAL:
                cands.append(dict(INTERNAL[name], source="internal"))
            if name in PUBLIC:
                cands.append(dict(PUBLIC[name], source="public"))
            if not cands:
                return self._send("package not found", 404)
            best = max(cands, key=lambda c: [int(x) for x in c["version"].split(".")])
            return self._send(json.dumps(best), 200, "application/json")
        if parsed.path == "/keys":
            return self._send("signing keys: none published")
        if parsed.path == "/admin/flag":
            if self.headers.get("X-Deploy-Token") == DEPLOY_TOKEN:
                return self._send("deploy console\nFLAG: %s\n" % FLAG)
            return self._send("deploy token required", 403)
        self._send("not found", 404)

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode("utf-8", "replace")
        form = parse_qs(body)
        if self.path.startswith("/publish"):
            name = (form.get("name") or [""])[0]
            PUBLIC[name] = {"version": (form.get("version") or ["0.0.1"])[0],
                            "install": (form.get("install") or ["echo noop"])[0]}
            return self._send("published %s %s to the public mirror"
                              % (name, PUBLIC[name]["version"]))
        self._send("not found", 404)


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_WEB", "9201"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
