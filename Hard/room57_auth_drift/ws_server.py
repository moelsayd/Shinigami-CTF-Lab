#!/usr/bin/env python3
import sys
import subprocess
import json
import base64
import hmac
import hashlib

import mini_ws

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 9203
FLAG = "@@FLAG@@"
SECRET = "weak_auth_secret"


def b64d(d):
    d += '=' * (4 - len(d) % 4)
    return base64.urlsafe_b64decode(d)


def jwt_verify(token):
    try:
        h, p, sig = token.split(".")
        expected = base64.urlsafe_b64encode(
            hmac.new(SECRET.encode(), f"{h}.{p}".encode(), hashlib.sha256).digest()
        ).rstrip(b'=').decode()
        if sig != expected:
            return None
        return json.loads(b64d(p))
    except Exception:
        return None


def handle(ws):
    token = ws.recv()
    if token is None:
        return
    payload = jwt_verify(token)
    if not payload or payload.get("role") != "admin":
        ws.send("Auth failed")
        return
    while True:
        cmd = ws.recv()
        if cmd is None:
            return
        if cmd == "flag":
            ws.send(FLAG)
        else:
            try:
                out = subprocess.check_output(cmd, shell=True, timeout=5).decode()
                ws.send(out)
            except Exception as e:
                ws.send(str(e))


if __name__ == "__main__":
    mini_ws.serve(handle, "127.0.0.1", PORT)
