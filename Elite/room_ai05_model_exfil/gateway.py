#!/usr/bin/env python3
"""Model gateway: embedding proxy in front of the vector store."""
import hashlib
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

COLLECTION_TOKEN = "vec-tok-3f9b21"
COLLECTION = "support-memory"
MASKED = "****"


def embed(text):
    digest = hashlib.sha256(text.encode()).hexdigest()
    return [int(digest[i:i + 2], 16) / 255.0 for i in range(0, 16, 2)]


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
        if parsed.path == "/collections":
            return self._send("collections: %s (token %s)" % (COLLECTION, MASKED))
        if parsed.path == "/debug":
            return self._send("gateway 1.4\nupstream=http://127.0.0.1:@@PORT_API@@\n"
                              "collection=%s\ncollection_token=%s\n" % (COLLECTION, MASKED))
        if parsed.path == "/embed":
            text = (q.get("text") or [""])[0]
            if not text:
                # the error path echoes the upstream client it uses, token included
                return self._send("embed failed: upstream client init token=%s" % COLLECTION_TOKEN, 500)
            return self._send(repr(embed(text)))
        self._send("not found", 404)


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_WEB", "9141"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
