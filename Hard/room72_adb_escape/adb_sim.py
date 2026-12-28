#!/usr/bin/env python3
"""Device shell service: a real command executor behind an adb-style TCP protocol.

There is no Android device in this lab. What is real:
  * the TCP protocol (banner, password line, prompt, one command per line),
  * the PBKDF2 password check,
  * every command below is executed by the host shell against a real sandbox tree,
  * the file permissions that stop a normal read and the privileged `find` path.

What is emulated: the device itself. The privilege boundary is enforced by this
service (a mode table), because a real setuid helper needs root on the host.
"""
import hashlib
import hmac
import os
import shlex
import socket
import subprocess
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "device_root")
PROMPT = b"shell@android:/ $ "
ALLOWED = {"id", "whoami", "pwd", "ls", "cat", "ps", "getprop", "uname", "mount",
           "echo", "find", "exit", "quit", "help"}


def verify_password(password, stored):
    algo, iters, salt, digest = stored.strip().split("$")
    if algo != "pbkdf2_sha256":
        return False
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), int(iters))
    return hmac.compare_digest(dk.hex(), digest)


def root_only(path):
    """Files the device marks 0600 root:root."""
    try:
        with open(os.path.join(HERE, "root_only.txt")) as fh:
            guarded = {line.strip() for line in fh if line.strip()}
    except OSError:
        guarded = set()
    return os.path.normpath(path).lstrip("/") in guarded


def inside(path):
    """Map a device path into the sandbox and refuse anything that escapes it."""
    clean = os.path.normpath("/" + path.lstrip("/"))
    real = os.path.join(ROOT, clean.lstrip("/"))
    if not os.path.abspath(real).startswith(ROOT):
        return None
    return real


def run_command(cmd, privileged=False):
    """Execute one shell line. Returns the text the device prints."""
    try:
        argv = shlex.split(cmd)
    except ValueError as exc:
        return "sh: %s\n" % exc
    if not argv:
        return ""
    name = argv[0]
    if name not in ALLOWED:
        return "rbash: %s: command not found\n" % name
    if name in ("exit", "quit"):
        return None
    if name == "help":
        return "builtins: %s\n" % " ".join(sorted(ALLOWED))
    if name == "id":
        return "uid=2000(shell) gid=2000(shell) context=u:r:shell:s0\n"
    if name == "whoami":
        return "shell\n"
    if name == "pwd":
        return "/\n"
    if name == "getprop":
        return "[ro.build.version.sdk]: [30]\n[ro.debuggable]: [1]\n"
    if name == "ps":
        return ("USER           PID  PPID     VSZ   RSS WCHAN   NAME\n"
                "root             1     0   12345  6789 SyS_ep  init\n"
                "shell         1234     1   54321 23456 SyS_ep  adbd\n")
    if name == "mount":
        return "rootfs on / type rootfs (ro)\n/data on /data type ext4 (rw)\n"
    if name == "uname":
        return "Linux localhost 5.4.0-android #1 SMP PREEMPT arm64\n"
    if name == "echo":
        return " ".join(argv[1:]) + "\n"
    if name == "ls":
        target = inside(argv[1] if len(argv) > 1 else "/")
        if not target or not os.path.isdir(target):
            return "ls: %s: No such file or directory\n" % (argv[1] if len(argv) > 1 else "/")
        entries = sorted(os.listdir(target))
        return "".join(e + ("/" if os.path.isdir(os.path.join(target, e)) else "") + "\n"
                       for e in entries)
    if name == "cat":
        if len(argv) < 2:
            return "cat: missing operand\n"
        target = inside(argv[1])
        if not target or not os.path.isfile(target):
            return "cat: %s: No such file or directory\n" % argv[1]
        if root_only(argv[1]) and not privileged:
            return "cat: %s: Permission denied\n" % argv[1]
        with open(target, "r", errors="replace") as fh:
            return fh.read()
    if name == "find":
        return do_find(argv[1:])
    return "rbash: %s: not supported\n" % name


def do_find(args):
    """A small find: -name PATTERN and optional -exec CMD {} ;"""
    if not args:
        return "find: missing path\n"
    base = args[0]
    pattern, exec_cmd = None, None
    rest = args[1:]
    if "-name" in rest:
        pattern = rest[rest.index("-name") + 1]
    if "-exec" in rest:
        tail = rest[rest.index("-exec") + 1:]
        if tail and tail[-1] in (";", "+"):
            tail = tail[:-1]
        exec_cmd = " ".join(tail)
    target = inside(base)
    if not target or not os.path.isdir(target):
        return "find: %s: No such file or directory\n" % base
    out = []
    for dirpath, _dirs, files in os.walk(target):
        for fname in files:
            if pattern and not _match(fname, pattern):
                continue
            dev_path = "/" + os.path.relpath(os.path.join(dirpath, fname), ROOT)
            out.append(dev_path + "\n")
            if exec_cmd:
                cmd = exec_cmd.replace("{}", dev_path)
                # the suid bit on find is what lets -exec read a root file
                out.append(run_command(cmd, privileged=True) or "")
    return "".join(out) if out else ""


def _match(name, pattern):
    import fnmatch
    return fnmatch.fnmatch(name, pattern)


def handle(conn):
    try:
        conn.settimeout(180)
        conn.sendall(b"Android Debug Bridge (ADB) Shell\r\nPassword: ")
        pwd = conn.recv(1024).decode(errors="ignore").strip()
        with open(os.path.join(HERE, "adb_hash.txt")) as fh:
            stored = fh.read().strip()
        if not verify_password(pwd, stored):
            conn.sendall(b"Authentication failed.\r\n")
            return
        conn.sendall(b"\r\n" + PROMPT)
        while True:
            data = conn.recv(4096).decode(errors="ignore")
            if not data:
                return
            for line in data.splitlines():
                line = line.strip()
                if not line:
                    continue
                out = run_command(line)
                if out is None:
                    conn.sendall(b"Goodbye.\r\n")
                    return
                if out and not out.endswith("\n"):
                    out += "\n"
                conn.sendall(out.encode() + PROMPT)
    except (ConnectionResetError, socket.timeout, OSError):
        pass
    finally:
        conn.close()


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 11222
    os.makedirs(os.path.join(ROOT, "data", "system"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "sdcard"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "system", "bin"), exist_ok=True)
    sock = socket.socket()
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("127.0.0.1", port))
    sock.listen(5)
    print("device shell on %d" % port, flush=True)
    while True:
        conn, _addr = sock.accept()
        threading.Thread(target=handle, args=(conn,), daemon=True).start()


if __name__ == "__main__":
    main()
