#!/usr/bin/env python3
"""Internal package mirror: the packages the legacy runner installs from."""
import http.server
import json
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14003
PACKAGES = {
    "internal-utils": {"version": "1.4.2", "maintainer": "platform@corp", "signature": "verified"},
    "corp-logger": {"version": "0.9.1", "maintainer": "platform@corp", "signature": "verified"},
    "legacy-build-helper": {"version": "2.0.0", "maintainer": "none (orphaned)", "signature": "prefix-only (8 hex chars)"},
}
INDEX = """<html><head><title>Dev Mirror</title></head><body><h1>Development Mirror</h1>
<p>Packages served to the legacy runner. Signature policy: see each package.</p>
<ul>%s</ul></body></html>"""


class H(http.server.BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def _send(self, body, ctype="application/json"):
        data = body.encode()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        if path == "/":
            items = "".join('<li><a href="/packages/%s">%s</a></li>' % (n, n) for n in sorted(PACKAGES))
            self._send(INDEX % items, "text/html")
        elif path.startswith("/packages/"):
            name = path.split("/packages/", 1)[1]
            if name in PACKAGES:
                self._send(json.dumps({"name": name, **PACKAGES[name]}))
            else:
                self.send_error(404)
        else:
            self.send_error(404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
