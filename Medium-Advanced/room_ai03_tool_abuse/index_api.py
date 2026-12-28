#!/usr/bin/env python3
"""Internal index service: trusts the agent key from the tool host."""
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

FLAG = "@@FLAG@@"
AGENT_KEY = "agent-tool-9d2f7b"


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, body, code=200):
        raw = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/health":
            return self._send("ok")
        if self.path.startswith("/internal/index"):
            if self.headers.get("X-Agent-Key") == AGENT_KEY:
                return self._send("index dump\nFLAG: %s\n" % FLAG)
            return self._send("agent key required", 403)
        self._send("not found", 404)


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_API", "9122"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
