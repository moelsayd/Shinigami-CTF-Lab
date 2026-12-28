#!/usr/bin/env python3
"""DNS zone viewer: the records the zone still holds."""
import http.server
import json
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14041
ZONES = {
    "corp.internal": {
        "A": [{"name": "portal", "value": "10.20.0.10", "state": "active"}],
        "CNAME": [
            {"name": "old-portal", "value": "retired-portal.corp.internal", "state": "active", "note": "decommissioned 2024, record never removed"},
            {"name": "wiki", "value": "wiki.corp.internal", "state": "active"},
        ],
        "TXT": [{"name": "@", "value": "v=spf1 -all"}],
    }
}
INDEX = """<html><head><title>Zone Viewer</title></head><body><h1>DNS zone viewer</h1>
<p>read-only mirror of the internal zone</p></body></html>"""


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
            self._send(INDEX, "text/html")
        elif u.path == "/zones":
            self._send(json.dumps(sorted(ZONES)))
        elif u.path.startswith("/zones/"):
            z = u.path.split("/zones/", 1)[1]
            if z in ZONES:
                self._send(json.dumps(ZONES[z]))
            else:
                self.send_error(404)
        else:
            self.send_error(404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
