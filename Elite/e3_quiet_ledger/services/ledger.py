#!/usr/bin/env python3
"""Quiet Ledger - boolean-blind SQL injection behind a keyword filter."""
import http.server, json, os, re, sqlite3, sys, threading
from urllib.parse import parse_qs, urlparse

PORT = int(os.environ.get("LAB_PORT_WEB") or (sys.argv[1] if len(sys.argv) > 1 else 8080))
FLAG = "@@FLAG@@"
LOCK = threading.Lock()
CON = sqlite3.connect(":memory:", check_same_thread=False)
CON.execute("CREATE TABLE articles (id INTEGER PRIMARY KEY, title TEXT, body TEXT)")
CON.execute("CREATE TABLE vault (id INTEGER PRIMARY KEY, secret TEXT)")
CON.execute("INSERT INTO vault (secret) VALUES (?)", (FLAG,))
for title in ["Q3 revenue review", "Board minutes", "Hiring plan", "Incident postmortem", "Roadmap draft"]:
    CON.execute("INSERT INTO articles (title, body) VALUES (?, ?)", (title, "internal"))
CON.commit()
BANNED = re.compile(r"union|sleep|benchmark|attach|pragma|load_extension|;|--|/\*|\*/", re.I)
PAGE = """<!doctype html><meta charset=utf-8><title>Ledger</title>
<body style="font-family:system-ui;background:#0b0e14;color:#c9d1d9;padding:2rem">
<h1>Ledger</h1><p><code>GET /api/search?q=revenue</code></p>
<p>The response only tells you how many records matched.</p></body>"""


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, payload, ctype="application/json"):
        data = payload.encode() if isinstance(payload, str) else payload
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/health":
            self._send(200, '{"ok":true}')
            return
        if not self.path.startswith("/api/search"):
            self._send(200, PAGE, "text/html")
            return
        query = parse_qs(urlparse(self.path).query).get("q", [""])[0]
        if BANNED.search(query):
            self._send(400, '{"error":"blocked by input filter"}')
            return
        sql = "SELECT id, title FROM articles WHERE title LIKE '%%%s%%'" % query
        try:
            with LOCK:
                rows = CON.execute(sql).fetchall()
        except sqlite3.Error:
            self._send(500, '{"error":"query failed"}')
            return
        self._send(200, json.dumps({"count": len(rows)}))


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
