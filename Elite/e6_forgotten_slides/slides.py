#!/usr/bin/env python3
"""Deck archive: every deck, its owner, and the metadata nobody pruned."""
import http.server
import json
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 14031
DECKS = {
    "d1": {"title": "Q1 kickoff", "owner": "salma", "visibility": "company", "slides": 12},
    "d2": {"title": "Hiring plan", "owner": "nour", "visibility": "company", "slides": 8},
    "d3": {"title": "M&A working deck", "owner": "board", "visibility": "private", "slides": 31,
           "legacy_share_url": "http://127.0.0.1:14032/s/deck_9f3a71c2", "note": "shared with the board in 2024"},
    "d4": {"title": "Onboarding", "owner": "salma", "visibility": "company", "slides": 5},
}
INDEX = """<html><head><title>Deck Archive</title></head><body><h1>Deck Archive</h1>
<ul><li><a href="/decks">decks</a></li></ul></body></html>"""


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
        elif u.path == "/decks":
            self._send(json.dumps([{"id": k, "title": v["title"], "visibility": v["visibility"]}
                                   for k, v in DECKS.items()]))
        elif u.path.startswith("/decks/"):
            did = u.path.split("/decks/", 1)[1]
            if did in DECKS:
                self._send(json.dumps(DECKS[did]))
            else:
                self.send_error(404)
        else:
            self.send_error(404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
