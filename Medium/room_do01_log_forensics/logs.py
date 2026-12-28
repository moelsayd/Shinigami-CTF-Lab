#!/usr/bin/env python3
"""Authentication log archive for the incident review."""
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LOG = """Jan 14 02:11:07 gate sshd[2210]: Failed password for invalid user oracle from 45.13.9.77 port 51422 ssh2
Jan 14 02:11:09 gate sshd[2211]: Failed password for invalid user test from 45.13.9.77 port 51424 ssh2
Jan 14 02:12:41 gate sshd[2219]: Failed password for deploy from 45.13.9.77 port 51501 ssh2
Jan 14 02:12:44 gate sshd[2220]: Accepted password for deploy from 45.13.9.77 port 51502 ssh2
Jan 14 02:12:45 gate sshd[2220]: pam_unix(sshd:session): session opened for user deploy by (uid=0)
Jan 14 02:15:02 gate sudo:   deploy : TTY=pts/0 ; PWD=/srv ; USER=root ; COMMAND=/bin/cat /etc/shadow
Jan 14 02:16:30 gate auditd[812]: token issued to 45.13.9.77 for scope=ops, value=ops-tok-51bd08
Jan 14 03:02:11 gate sshd[2401]: Failed password for deploy from 10.4.4.9 port 40122 ssh2
Jan 14 03:02:15 gate sshd[2402]: Accepted password for deploy from 10.4.4.9 port 40124 ssh2
Jan 14 03:02:40 gate auditd[812]: token issued to 10.4.4.9 for scope=ops, value=ops-tok-dead00
Jan 14 03:03:02 gate sshd[2403]: Received disconnect from 10.4.4.9: session closed by operator (change window CHG-4471)
"""
PAGE = "<h1>gate auth archive</h1><p>GET /auth.log</p>"


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, body, code=200, ctype="text/html; charset=utf-8"):
        raw = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path.startswith("/auth.log"):
            return self._send(LOG, 200, "text/plain; charset=utf-8")
        self._send(PAGE)


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_WEB", "9301"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
