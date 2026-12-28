#!/usr/bin/env python3
"""Start every lab through the engine, record the result, stop it again.

    python3 tests/smoke_all_v26.py 1 30      # orders 1..30, appends to the JSON
    python3 tests/smoke_all_v26.py           # every room
"""
import json
import os
import re
import subprocess
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABCTL = os.path.join(REPO, "labctl")
OUT = os.path.join(REPO, "tests", "smoke-v2.6.json")
ENV = dict(os.environ, LABS_NO_GATE="1")


def rooms():
    found = []
    for dirpath, _, filenames in os.walk(REPO):
        if "room.json" in filenames:
            j = json.load(open(os.path.join(dirpath, "room.json")))
            found.append((j["order"], j["id"], j.get("level", ""), os.path.relpath(dirpath, REPO)))
    return sorted(found)


def main():
    lo = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    hi = int(sys.argv[2]) if len(sys.argv) > 2 else 10 ** 6
    data = {"generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "rooms": {}}
    if os.path.exists(OUT) and len(sys.argv) > 2:
        data = json.load(open(OUT))
    todo = [r for r in rooms() if lo <= r[0] <= hi]
    ok = 0
    for order, rid, level, rel in todo:
        p = subprocess.run([sys.executable, LABCTL, "start", rid], cwd=REPO, env=ENV,
                           capture_output=True, text=True, timeout=120)
        out = p.stdout + p.stderr
        running = [l for l in out.splitlines() if l.startswith("running:")]
        down = re.findall(r"(\w+):\d+ down", out)
        data["rooms"][rid] = {"order": order, "level": level, "path": rel,
                              "started": bool(running), "down": down,
                              "detail": running[0] if running else out.strip().splitlines()[-2:]}
        ok += bool(running) and not down
        subprocess.run([sys.executable, LABCTL, "stop", rid], cwd=REPO, env=ENV,
                       capture_output=True, text=True, timeout=60)
        print("%-40s %s%s" % (rid, "up" if running else "FAILED",
                              ("  down: " + ",".join(down)) if down else ""))
    all_rooms = json.load(open(OUT))["rooms"] if os.path.exists(OUT) else {}
    all_rooms.update(data["rooms"])
    total = len(all_rooms)
    good = sum(1 for v in all_rooms.values() if v["started"] and not v["down"])
    data["rooms"] = all_rooms
    data["summary"] = {"total": total, "up": good}
    data["generated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    with open(OUT, "w") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
    print("\nbatch ok %d/%d   recorded up %d/%d" % (ok, len(todo), good, total))


if __name__ == "__main__":
    main()
