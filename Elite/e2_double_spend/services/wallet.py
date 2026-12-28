#!/usr/bin/env python3
"""Double Spend - a wallet that checks the balance, sleeps, then spends it."""
import http.server, json, os, sqlite3, sys, time

PORT = int(os.environ.get("LAB_PORT_WEB") or (sys.argv[1] if len(sys.argv) > 1 else 8080))
FLAG = "@@FLAG@@"
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wallet.db")
COUPON, PRICE = "WELCOME50", 50


def connect():
    con = sqlite3.connect(DB, timeout=10)
    con.execute("CREATE TABLE IF NOT EXISTS wallet (id INTEGER PRIMARY KEY, balance INTEGER)")
    con.execute("CREATE TABLE IF NOT EXISTS redemptions (id INTEGER PRIMARY KEY AUTOINCREMENT, at REAL)")
    con.execute("INSERT OR IGNORE INTO wallet (id, balance) VALUES (1, 100)")
    con.commit()
    return con


connect().close()


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, payload):
        data = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/health":
            self._send(200, {"ok": True})
        elif self.path.startswith("/api/wallet"):
            con = connect()
            balance = con.execute("SELECT balance FROM wallet WHERE id = 1").fetchone()[0]
            used = con.execute("SELECT COUNT(*) FROM redemptions").fetchone()[0]
            con.close()
            self._send(200, {"balance": balance, "redemptions": used})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        if not self.path.startswith("/api/redeem"):
            self._send(404, {"error": "not found"})
            return
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        except ValueError:
            self._send(400, {"error": "bad json"})
            return
        if body.get("code") != COUPON:
            self._send(400, {"error": "unknown coupon"})
            return
        con = connect()
        balance = con.execute("SELECT balance FROM wallet WHERE id = 1").fetchone()[0]
        if balance < PRICE:
            con.close()
            self._send(400, {"error": "insufficient balance", "balance": balance})
            return
        time.sleep(0.15)  # the gap between the check and the write
        con.execute("UPDATE wallet SET balance = balance - ? WHERE id = 1", (PRICE,))
        con.execute("INSERT INTO redemptions (at) VALUES (?)", (time.time(),))
        con.commit()
        new_balance = con.execute("SELECT balance FROM wallet WHERE id = 1").fetchone()[0]
        con.close()
        if new_balance < 0:
            self._send(200, {"balance": new_balance, "flag": FLAG,
                             "note": "you spent money the wallet did not have"})
        else:
            self._send(200, {"balance": new_balance})


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
