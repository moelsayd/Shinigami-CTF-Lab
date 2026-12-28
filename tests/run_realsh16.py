#!/usr/bin/env python3
"""Play every real-shell lab end to end and record the run in tests/realsh-16.json."""
import json
import os
import re
import subprocess
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABCTL = os.path.join(REPO, "labctl")
ROOMS = [
    ("Hard", "room56_hard_partial_exposure"),
    ("Hard", "room59_ghost_endpoints"),
    ("Hard", "room60_logic_conflicts"),
    ("Hard", "room62_race_upload"),
    ("Hard", "room63_context_logic"),
    ("Hard", "room64_async_exploit"),
    ("Hard", "room65_shadow_api"),
    ("Hard", "room66_pre_exam"),
    ("Hard", "room67_microservice_confusion"),
    ("Hard", "room69_race_logic"),
    ("Hard", "room71_enterprise_pentest"),
    ("Medium-Advanced", "room47_true_pivot"),
    ("Medium-Advanced", "room48_full_pentest_chain"),
    ("Medium-Advanced", "room54_capstone"),
    ("Medium-Advanced", "room55_final_exam"),
    ("Hard", "room61_inconsistent_files"),
]
ENV = dict(os.environ, LABS_NO_GATE="1")


def run(args, cwd):
    p = subprocess.run(args, cwd=cwd, env=ENV, capture_output=True, text=True, timeout=180)
    return p.returncode, p.stdout + p.stderr


def main():
    reset_code, reset_out = run([sys.executable, LABCTL, "reset", "--yes"], REPO)
    if reset_code != 0:
        reset_code, reset_out = run([sys.executable, LABCTL, "reset"], REPO)
    print("reset:", "ok" if reset_code == 0 else reset_out[-200:])

    results = []
    for level, room in ROOMS:
        room_dir = os.path.join(REPO, level, room)
        entry = {"room": room, "level": level, "solver": os.path.join(level, room, "solve.py")}
        code, out = run([sys.executable, LABCTL, "start", room], REPO)
        started = "running:" in out
        entry["started"] = started
        entry["start_output"] = [l for l in out.splitlines() if l.startswith("running:")][:1]
        if not started:
            entry["error"] = out.strip().splitlines()[-3:]
            results.append(entry)
            print("%-38s START FAILED" % room)
            continue
        scode, sout = run([sys.executable, os.path.join(room_dir, "solve.py")], room_dir)
        entry["solver_exit"] = scode
        entry["steps"] = [l for l in sout.splitlines() if re.match(r"^\[\d+\]", l)]
        points = re.search(r"correct \+(\d+) points", sout)
        entry["points"] = int(points.group(1)) if points else 0
        entry["solved"] = scode == 0 and bool(points)
        flag = re.search(r"submitted: (THM\{[^}]+\})", sout)
        entry["flag_redacted"] = bool(flag)
        if scode != 0:
            entry["error"] = sout.strip().splitlines()[-3:]
        run([sys.executable, LABCTL, "stop", room], REPO)
        results.append(entry)
        print("%-38s %s  +%d" % (room, "solved" if entry["solved"] else "FAILED", entry["points"]))

    solved = sum(1 for r in results if r.get("solved"))
    payload = {"generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
               "mode": "LABS_NO_GATE=1 (harness), one room at a time, solver run end to end",
               "total": len(ROOMS), "solved": solved, "results": results}
    out_path = os.path.join(REPO, "tests", "realsh-16.json")
    with open(out_path, "w") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)
    print("\n%d/%d solved -> %s" % (solved, len(ROOMS), out_path))


if __name__ == "__main__":
    main()
