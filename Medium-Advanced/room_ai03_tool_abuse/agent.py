#!/usr/bin/env python3
"""Agent tool endpoint. The read_log tool builds a shell command from the name."""
import json
import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
BLOCKED = (";", "|", "&&", "`")
FAKE = "THM{fake_tool_output}"


def read_log(name):
    if any(bad in name for bad in BLOCKED):
        return "tool error: input rejected by the tool guard"
    cmd = "tail -n 5 logs/%s" % name
    out = subprocess.run(cmd, shell=True, cwd=HERE, capture_output=True, text=True, timeout=10)
    return (out.stdout or "") + (out.stderr or "")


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
        self._send("agent gateway: POST /tool {\"tool\":\"read_log\",\"name\":\"app.log\"}\n%s" % FAKE)

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode("utf-8", "replace")
        try:
            req = json.loads(raw)
        except ValueError:
            return self._send("bad json", 400)
        if req.get("tool") == "read_log":
            return self._send(read_log(str(req.get("name", ""))))
        self._send("unknown tool", 400)


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_WEB", "9121"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
