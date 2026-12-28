#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Convert a legacy room from the puppet ssh_sim to the real-shell + vault model.

Usage: python3 tools/convert_to_realsh.py <room_dir> <shell_port> <vault_port> [--keep-flag-file]

It does the mechanical half of the conversion (the half that is identical for
every room in the set):
  1. copies realsh.py and vault.py into the room
  2. rewrites start.sh: vault first, then the room's own services, then the shell
  3. adds the vault port to room.json and its health checks
  4. deletes ssh_sim.py / adb_sim.py and any flag file that would put the flag on disk

It does NOT write the room's solve.py: that part is specific to each chain.
"""
import json
import os
import re
import shutil
import sys

TEMPLATES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "realsh_templates")


def main():
    room = os.path.abspath(sys.argv[1])
    shell_port = int(sys.argv[2])
    vault_port = int(sys.argv[3])
    keep_flag = "--keep-flag-file" in sys.argv
    manifest = json.load(open(os.path.join(room, "room.json")))
    rid = manifest["id"]

    for name in ("realsh.py", "vault.py"):
        src = os.path.join(TEMPLATES, name)
        dst = os.path.join(room, name)
        text = open(src).read().replace("@SHELL_PORT@", str(shell_port)).replace("@VAULT_PORT@", str(vault_port))
        open(dst, "w").write(text)

    # start.sh: keep every service line that is not the old shell, add vault first
    start = open(os.path.join(room, "start.sh")).read().splitlines()
    kept = [l for l in start if not re.search(r"(ssh_sim|ssh_simulator|adb_sim)\.py", l) and not l.strip().startswith("pkill -f \"python3 (ssh_sim|ssh_simulator|adb_sim)")]
    body = []
    for line in kept:
        if line.startswith("#!") or line.strip().startswith("ROOM=") or line.strip().startswith("ROOM_DIR="):
            body.append(line)
    header = "\n".join(body) if body else "#!/bin/bash\nROOM=\"$(cd \"$(dirname \"$0\")\" && pwd)\""
    services = [l for l in kept if re.search(r"python3 .*\.py", l) and not re.search(r"curl|grep", l)]
    services = [l for l in services if "vault.py" not in l and "realsh.py" not in l]
    tail = [l for l in kept if "curl -s" in l or "Room initialized" in l]
    script = [header, 'cd "$ROOM"', 'rm -rf "$ROOM/home"',
              "python3 vault.py %d >/dev/null 2>&1 & echo $! > .vault.pid" % vault_port,
              "sleep 1"]
    script += [l.strip() for l in services]
    script.append("python3 realsh.py %d >/dev/null 2>&1 & echo $! > .shell.pid" % shell_port)
    script.append("sleep 2")
    script += [l.strip() for l in tail]
    open(os.path.join(room, "start.sh"), "w").write("\n".join(script) + "\n")

    # manifest
    ports = manifest.setdefault("ports", {})
    for old in ("ssh", "adb"):
        if old in ports:
            ports.pop(old)
    ports["shell"] = shell_port
    ports["vault"] = vault_port
    manifest.setdefault("health", [])
    manifest["health"] = [h for h in manifest["health"] if h.get("port") not in ("ssh", "adb")]
    manifest["health"].append({"port": "vault", "path": "/health"})
    manifest["health"].append({"port": "shell"})
    json.dump(manifest, open(os.path.join(room, "room.json"), "w"), ensure_ascii=False, indent=2)

    # remove the puppet and any on-disk flag
    for name in ("ssh_sim.py", "ssh_simulator.py", "adb_sim.py", "adb_simulator.py"):
        path = os.path.join(room, name)
        if os.path.exists(path):
            os.remove(path)
    if not keep_flag:
        root = os.path.join(room, "root")
        if os.path.isdir(root):
            shutil.rmtree(root)
    print("converted %s: shell %d, vault %d" % (rid, shell_port, vault_port))
    print("next: write solve.py for this chain, then run it")


if __name__ == "__main__":
    main()
