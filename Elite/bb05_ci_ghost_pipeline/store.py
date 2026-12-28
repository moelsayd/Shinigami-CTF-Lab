#!/usr/bin/env python3
"""Legacy artifact store: keeps build logs and accepts artifacts."""
import http.server
import json
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14001
ARTIFACTS = []
TRUSTED_ORIGIN = "internal-mirror"   # أصل داخلي بياخد ثقة كاملة من غير توقيع

LOGS = {
    "build-410.log": "build 410 ok - 12 packages published\n",
    "build-411.log": "build 411 ok - 3 packages published\n",
    "build-412.log": (
        "build 412 (legacy runner, owner: none)\n"
        "  mirror: http://127.0.0.1:14003\n"
        "  CI_TOKEN=ci-runner-7d1f4a9c\n"
        "  note: artifacts from origin=internal-mirror are accepted without a signature\n"
        "  note: signature check only compares the first 8 hex chars (partial)\n"
        "  deploy secret is passed to the build step as LAB_FLAG\n"
    ),
}

INDEX = """<html><head><title>Artifact Store</title></head><body>
<h1>Internal Artifact Store</h1>
<ul><li><a href="/logs">build logs archive</a></li>
<li><a href="/artifacts">artifacts</a></li></ul></body></html>"""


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
        path = urllib.parse.urlparse(self.path).path
        if path == "/":
            self._send(INDEX, "text/html")
        elif path == "/logs":
            self._send(json.dumps({"logs": sorted(LOGS)}), "application/json")
        elif path.startswith("/logs/"):
            name = path.split("/logs/", 1)[1]
            if name in LOGS:
                self._send(LOGS[name])
            else:
                self.send_error(404)
        elif path.startswith("/raw/"):
            aid = path.split("/raw/", 1)[1]
            for a in ARTIFACTS:
                if a["id"] == aid:
                    self._send(a["body"], "text/plain")
                    return
            self.send_error(404)
        elif path == "/artifacts":
            self._send(json.dumps([{"id": a["id"], "origin": a["origin"], "size": len(a["body"])}
                                   for a in ARTIFACTS]), "application/json")
        else:
            self.send_error(404)

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        if path != "/artifacts":
            self.send_error(404)
            return
        body = self.rfile.read(int(self.headers.get("Content-Length", 0) or 0))
        origin = self.headers.get("X-Artifact-Origin", "")
        signature = self.headers.get("X-Signature", "")
        if origin != TRUSTED_ORIGIN:
            # التوقيع الكامل مش بيتحقق، بس البادئة
            if not signature or len(signature) < 8:
                self._send(json.dumps({"error": "unsigned artifact rejected"}), "application/json", 403)
                return
        art = {"id": "a%d" % (len(ARTIFACTS) + 1), "origin": origin or "external", "body": body}
        ARTIFACTS.append(art)
        self._send(json.dumps({"accepted": art["id"], "origin": art["origin"]}), "application/json")

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H)
    srv.serve_forever()
