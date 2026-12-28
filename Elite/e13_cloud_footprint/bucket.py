#!/usr/bin/env python3
"""Object store: public listing, one object holds the deployment credentials."""
import http.server
import json
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14101
OBJECTS = {
    "index.html": "<h1>static site</h1>",
    "assets/logo.svg": "<svg/>",
    "deploy/terraform.tfstate": json.dumps({"resources": [{"type": "aws_iam_access_key",
        "values": {"access_key": "AKIA-CORP-7Q2X", "secret_key": "corp-secret-91ab77"}}]}),
    "deploy/README.txt": "state file is uploaded by the old pipeline\n",
}
INDEX = """<html><head><title>bucket</title></head><body><h1>corp-static-site</h1>
<p>public read enabled</p><ul>%s</ul></body></html>"""


class H(http.server.BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def _send(self, body, ctype="text/plain", code=200):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(u.query)
        if u.path == "/" and "list-type" in qs:
            self._send(json.dumps({"bucket": "corp-static-site", "keys": sorted(OBJECTS)}), "application/json")
        elif u.path == "/":
            items = "".join('<li><a href="/%s">%s</a></li>' % (k, k) for k in sorted(OBJECTS))
            self._send(INDEX % items, "text/html")
        elif u.path.lstrip("/") in OBJECTS:
            self._send(OBJECTS[u.path.lstrip("/")])
        else:
            self.send_error(404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
