#!/usr/bin/env python3
"""Minimal RFC 6455 WebSocket server for rooms 57 and 65 (standard library only).

Replaces the `websockets` package. It implements the handshake, reads masked
client frames (text, close, ping) and sends text frames. The handler receives a
connection object with `recv()` (returns str or None when the peer closes) and
`send(str)`.
"""
import base64
import hashlib
import socket
import struct
import threading

GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"


class WSConn(object):
    def __init__(self, conn):
        self.conn = conn
        self.buf = b""

    # ---------------------------------------------------------------- reading
    def _read(self, n):
        while len(self.buf) < n:
            chunk = self.conn.recv(4096)
            if not chunk:
                return None
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def recv(self):
        head = self._read(2)
        if not head:
            return None
        b1, b2 = head[0], head[1]
        opcode = b1 & 0x0F
        masked = b2 & 0x80
        length = b2 & 0x7F
        if length == 126:
            ext = self._read(2)
            if not ext:
                return None
            length = struct.unpack(">H", ext)[0]
        elif length == 127:
            ext = self._read(8)
            if not ext:
                return None
            length = struct.unpack(">Q", ext)[0]
        mask = self._read(4) if masked else b"\x00\x00\x00\x00"
        if mask is None:
            return None
        payload = self._read(length) if length else b""
        if payload is None:
            return None
        if masked:
            payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        if opcode == 0x8:          # close
            return None
        if opcode == 0x9:          # ping
            self._send_frame(0xA, payload)
            return self.recv()
        return payload.decode("utf-8", "replace")

    # ---------------------------------------------------------------- writing
    def _send_frame(self, opcode, data):
        header = bytearray([0x80 | opcode])
        n = len(data)
        if n < 126:
            header.append(n)
        elif n < 65536:
            header.append(126)
            header += struct.pack(">H", n)
        else:
            header.append(127)
            header += struct.pack(">Q", n)
        self.conn.sendall(bytes(header) + data)

    def send(self, text):
        self._send_frame(0x1, text.encode("utf-8"))


def _handshake(conn):
    data = b""
    while b"\r\n\r\n" not in data:
        chunk = conn.recv(4096)
        if not chunk:
            return None
        data += chunk
    key = ""
    for line in data.decode("latin-1").split("\r\n"):
        if line.lower().startswith("sec-websocket-key:"):
            key = line.split(":", 1)[1].strip()
    if not key:
        return None
    accept = base64.b64encode(hashlib.sha1((key + GUID).encode()).digest()).decode()
    conn.sendall((
        "HTTP/1.1 101 Switching Protocols\r\n"
        "Upgrade: websocket\r\n"
        "Connection: Upgrade\r\n"
        "Sec-WebSocket-Accept: %s\r\n\r\n" % accept
    ).encode())
    return WSConn(conn)


def _serve_one(conn, handler):
    try:
        ws = _handshake(conn)
        if ws:
            handler(ws)
    except Exception:
        pass
    finally:
        try:
            conn.close()
        except Exception:
            pass


def serve(handler, host, port):
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((host, port))
    srv.listen(8)
    print("WS on %d" % port, flush=True)
    while True:
        conn, _ = srv.accept()
        t = threading.Thread(target=_serve_one, args=(conn, handler))
        t.daemon = True
        t.start()
