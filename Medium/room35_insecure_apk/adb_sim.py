#!/usr/bin/env python3
"""adb-style transfer service: a real protocol over a real device tree.

The device is emulated (there is no Android host here), but the service reads
real files from `device_root/`, streams their bytes with the OKAY/length frame
and answers FAIL when the path does not exist.
"""
import os
import socket
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "device_root")


def resolve(path):
    clean = os.path.normpath("/" + path.lstrip("/"))
    real = os.path.join(ROOT, clean.lstrip("/"))
    if not os.path.abspath(real).startswith(ROOT):
        return None
    return real


def handle(conn):
    try:
        conn.settimeout(30)
        conn.sendall(b"Android Debug Bridge version 1.0.41\n")
        line = conn.recv(4096).decode(errors="ignore").strip()
        parts = line.split()
        if parts and parts[0] == "adb":
            parts = parts[1:]
        if len(parts) >= 2 and parts[0] == "pull":
            target = resolve(parts[-1])
            if not target or not os.path.isfile(target):
                msg = ("file not found: %s" % parts[-1]).encode()
                conn.sendall(b"FAIL" + ("%08x" % len(msg)).encode() + msg)
                return
            with open(target, "rb") as fh:
                blob = fh.read()
            conn.sendall(b"OKAY" + ("%08x" % len(blob)).encode() + blob)
            return
        conn.sendall(b"ERR unknown command\n")
    except (ConnectionResetError, socket.timeout, OSError):
        pass
    finally:
        conn.close()


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5556
    sock = socket.socket()
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("127.0.0.1", port))
    sock.listen(5)
    print("adb bridge on %d" % port, flush=True)
    while True:
        conn, _addr = sock.accept()
        threading.Thread(target=handle, args=(conn,), daemon=True).start()


if __name__ == "__main__":
    main()
