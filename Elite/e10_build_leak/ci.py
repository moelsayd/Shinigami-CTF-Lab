#!/usr/bin/env python3
"""CI log archive: every job, every line, secrets included."""
import http.server
import json
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14071
JOBS = {
    "job-101": "checkout ok\nnpm ci ok\ntests ok\n",
    "job-102": "checkout ok\ndocker login registry.corp -u ci -p ci_pat_3f9a12c8\npush ok\n",
    "job-103": "checkout ok\nlint failed\n",
}
INDEX = """<html><head><title>CI Archive</title></head><body><h1>CI log archive</h1>
<ul>%s</ul></body></html>"""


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
            items = "".join('<li><a href="/logs/%s">%s</a></li>' % (j, j) for j in sorted(JOBS))
            self._send(INDEX % items, "text/html")
        elif u.path == "/jobs":
            self._send(json.dumps(sorted(JOBS)))
        elif u.path.startswith("/logs/"):
            j = u.path.split("/logs/", 1)[1]
            if j in JOBS:
                self._send(JOBS[j], "text/plain")
            else:
                self.send_error(404)
        else:
            self.send_error(404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
