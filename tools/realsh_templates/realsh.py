#!/usr/bin/env python3
"""Real shell service for room56 (standard library only).

A pty-backed bash, logged in as the room's service account. There is no root on
the target platform, so the boundary is the account itself: the flag is not on
this filesystem at all, it lives in vault.py and is released only to a caller
holding this account's token.
"""
import hmac
import os
import shutil
import pty
import secrets
import select
import socket
import sys
import threading

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else @SHELL_PORT@
ROOM_DIR = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.join(ROOM_DIR, "home", "operator")
PASS_FILE = os.path.join(ROOM_DIR, "ssh_pass.txt")
USER = "operator"

os.makedirs(HOME, exist_ok=True)
if not os.path.exists(PASS_FILE):
    with open(PASS_FILE, "w") as fh:
        fh.write(secrets.token_urlsafe(9))
    os.chmod(PASS_FILE, 0o600)
PASSWORD = open(PASS_FILE).read().strip()


def readline(conn, limit=256):
    data = b""
    while len(data) < limit:
        ch = conn.recv(1)
        if not ch or ch in b"\r\n":
            break
        data += ch
    return data.decode("utf-8", "replace").strip()


def bridge(conn):
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(HOME)
        os.environ["HOME"] = HOME
        os.environ["PS1"] = "operator@svc:~$ "
        os.environ["PATH"] = os.environ.get("PATH", "/usr/bin:/bin")
        shell = shutil.which("bash") or shutil.which("sh") or "/bin/sh"
        os.execv(shell, [os.path.basename(shell), "--noprofile", "--norc", "-i"])
        os._exit(1)

    def to_child():
        try:
            while True:
                data = conn.recv(4096)
                if not data:
                    break
                os.write(fd, data)
        except Exception:
            pass
        finally:
            try:
                os.write(fd, b"exit\n")
            except Exception:
                pass

    threading.Thread(target=to_child, daemon=True).start()
    try:
        while True:
            r, _, _ = select.select([fd], [], [], 120)
            if not r:
                break
            chunk = os.read(fd, 4096)
            if not chunk:
                break
            conn.sendall(chunk)
    except Exception:
        pass
    finally:
        try:
            os.close(fd)
        except Exception:
            pass
        os.waitpid(pid, os.WNOHANG)


def handle(conn):
    try:
        conn.sendall(b"SSH-2.0-OpenSSH_8.9p1\r\nlogin: ")
        user = readline(conn)
        conn.sendall(b"Password: ")
        password = readline(conn)
        if user != USER or not hmac.compare_digest(password, PASSWORD):
            conn.sendall(b"Permission denied.\r\n")
            return
        conn.sendall(b"\r\nService account shell. Type exit to leave.\r\n")
        bridge(conn)
    except Exception:
        pass
    finally:
        try:
            conn.close()
        except Exception:
            pass


def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", PORT))
    srv.listen(8)
    print("Shell on %d" % PORT, flush=True)
    while True:
        conn, _ = srv.accept()
        threading.Thread(target=handle, args=(conn,), daemon=True).start()


if __name__ == "__main__":
    main()
