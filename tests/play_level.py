#!/usr/bin/env python3
"""Play every lab in one level end to end: start, run its solve.py, submit, stop.

    python3 tests/play_level.py Easy
    python3 tests/play_level.py Medium --no-reset

Writes tests/play-<level>.json with the result per room.
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LABCTL = str(REPO / "labctl")
OUT_DIR = REPO / "tests"
ENV = dict(os.environ, LABS_NO_GATE="1")  # level-test mode: gating is proven by tests/walk_levels.py


def run(args, cwd):
    p = subprocess.run([sys.executable, LABCTL] + args, cwd=str(REPO), env=ENV,
                       capture_output=True, text=True, timeout=180)
    return p.returncode, (p.stdout + p.stderr)


def main():
    level = sys.argv[1]
    if "--no-reset" not in sys.argv:
        run(["reset", "--yes"], REPO)
    rooms = []
    for mf in (REPO / level).glob("*/room.json"):
        d = json.loads(mf.read_text())
        d["_dir"] = mf.parent
        rooms.append(d)
    rooms.sort(key=lambda r: r["order"])

    results = []
    for room in rooms:
        entry = {"room": room["id"], "order": room["order"]}
        code, out = run(["start", room["id"]], REPO)
        if "running:" not in out and "Room initialized" not in out:
            entry["started"] = False
            entry["error"] = out.strip()[-300:]
            results.append(entry)
            print("%-40s START FAILED" % room["id"])
            break
        entry["started"] = True
        time.sleep(1.0)  # let the room settle before the solver knocks
        solver = room["_dir"] / "solve.py"
        if not solver.exists():
            entry["solved"] = False
            entry["error"] = "no solve.py"
            results.append(entry)
            print("%-40s no solver" % room["id"])
            continue
        try:
            port = json.loads((Path.home() / ".shinigami-labs" / "state.json").read_text())["ports"]
            first_port = str(next(iter(port.values())))
        except Exception:
            first_port = ""
        p = subprocess.run([sys.executable, str(solver)] + ([first_port] if first_port else []),
                           cwd=str(room["_dir"]), capture_output=True, text=True, timeout=180)
        sout = p.stdout + p.stderr
        if p.returncode != 0:
            # one retry: a room that just came up can answer late on a loaded box
            time.sleep(1.5)
            run(["start", room["id"]], REPO)
            p = subprocess.run([sys.executable, str(solver)] + ([first_port] if first_port else []),
                               cwd=str(room["_dir"]), capture_output=True, text=True, timeout=180)
            sout = p.stdout + p.stderr
        found = re.findall(r"THM\{[^}]+\}", sout)
        if found and "correct +" not in sout and "already solved" not in sout:
            code, sub = run(["submit", room["id"], found[-1]], REPO)
            sout += "\n" + sub
        entry["steps"] = [l for l in sout.splitlines() if l.startswith("[")][:6]
        entry["solver_exit"] = p.returncode
        accepted = "correct +" in sout or "already solved" in sout
        entry["solved"] = p.returncode == 0 and accepted
        if not entry["solved"]:
            entry["error"] = sout.strip().splitlines()[-3:]
        results.append(entry)
        print("%-40s %s" % (room["id"], "solved" if entry["solved"] else "FAILED"))
        run(["stop", room["id"]], REPO)

    solved = sum(1 for r in results if r.get("solved"))
    out_path = OUT_DIR / ("play-%s.json" % level.lower())
    payload = {"level": level, "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
               "total": len(rooms), "solved": solved, "results": results}
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False))
    print("\n%s: %d/%d solved -> %s" % (level, solved, len(rooms), out_path))
    sys.exit(0 if solved == len(rooms) else 1)


if __name__ == "__main__":
    main()
