#!/usr/bin/env python3
"""Northwind wallet: blind search, a coupon that can be redeemed twice, and a
token that unlocks at a balance the wallet was never meant to reach."""
import http.server
import json
import os
import sqlite3
import sys
import threading
import time
import urllib.parse

PORT = int(os.environ.get("LAB_PORT_WEB") or (sys.argv[1] if len(sys.argv) > 1 else 8090))
ROOM_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLAG = "@@FLAG@@"
DB = os.path.join(ROOM_DIR, "wallet.db")
LOCK = threading.Lock()

COUPON = "ELITE-WALLET-2026"


def db():
    conn = sqlite3.connect(DB, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def seed():
    conn = db()
    conn.execute("CREATE TABLE IF NOT EXISTS wallet (id INTEGER PRIMARY KEY, balance INTEGER)")
    conn.execute("CREATE TABLE IF NOT EXISTS coupons (code TEXT, value INTEGER, uses INTEGER)")
    conn.execute("DELETE FROM wallet")
    conn.execute("DELETE FROM coupons")
    conn.execute("INSERT INTO wallet VALUES (1, 0)")
    conn.execute("INSERT INTO coupons VALUES (?, 100, 0)", (COUPON,))
    conn.commit()
    conn.close()


PAGE = """<!DOCTYPE html><html><head><title>Northwind Wallet</title></head><body>
<h1>Northwind Wallet</h1><p>balance: %d</p>
<form action="/search"><input name="q" placeholder="search notes"><button>Search</button></form>
<p>%s</p>
<form method="post" action="/redeem"><input name="code" placeholder="coupon"><button>Redeem</button></form>
</body></html>"""


class Handler(http.server.BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def _send(self, code, body, ctype="text/html"):
        self.send_response(code)
        self.send_header("Content-type", ctype)
        self.end_headers()
        self.wfile.write(body.encode())

    def balance(self):
        conn = db()
        row = conn.execute("SELECT balance FROM wallet WHERE id=1").fetchone()
        conn.close()
        return row[0] if row else 0

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)
        if parsed.path == "/health":
            self._send(200, "ok", "text/plain")
        elif parsed.path == "/":
            self._send(200, PAGE % (self.balance(), "Enter a search term."))
        elif parsed.path == "/search":
            q = qs.get("q", [""])[0]
            low = q.lower()
            # the keyword filter only knows the words it was told about
            if "union" in low or "--" in low or "sleep" in low:
                self._send(200, PAGE % (self.balance(), "Search rejected."))
                return
            conn = db()
            try:
                hits = conn.execute(
                    "SELECT count(*) FROM coupons WHERE code LIKE '" + q + "%'").fetchone()[0]
                result = "matches: %d" % hits
            except Exception as exc:
                result = "error: %s" % exc
            finally:
                conn.close()
            self._send(200, PAGE % (self.balance(), result))
        elif parsed.path == "/admin/token":
            if self.balance() >= 300:
                self._send(200, "token: %s\n" % FLAG, "text/plain")
            else:
                self._send(403, "balance too low\n", "text/plain")
        else:
            self._send(404, "not found", "text/plain")

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path != "/redeem":
            self._send(404, "not found", "text/plain")
            return
        length = int(self.headers.get("Content-Length", 0))
        code = urllib.parse.parse_qs(self.rfile.read(length).decode()).get("code", [""])[0]
        conn = db()
        row = conn.execute("SELECT value, uses FROM coupons WHERE code=?", (code,)).fetchone()
        if not row:
            conn.close()
            self._send(404, "unknown coupon", "text/plain")
            return
        if row["uses"] >= 1:
            conn.close()
            self._send(409, "coupon already used", "text/plain")
            return
        # check, then write: the window between them is the whole exam
        time.sleep(0.4)
        conn.execute("UPDATE wallet SET balance = balance + ? WHERE id=1", (row["value"],))
        conn.execute("UPDATE coupons SET uses = uses + 1 WHERE code=?", (code,))
        conn.commit()
        conn.close()
        self._send(200, "redeemed %s\n" % code, "text/plain")

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    seed()
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
