#!/usr/bin/env python3
"""Start every room through the engine, check its health, stop it.

Usage: python3 tests/smoke.py [level ...]      (default: every level)
Writes tests/smoke-report.json.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV = dict(os.environ, LABS_HOME=os.environ.get("LABS_HOME", "/tmp/labtest-smoke"), LABS_NO_GATE="1")


def main(levels):
    listing = subprocess.run(["./labctl", "rooms", "--json"], cwd=str(ROOT), env=ENV,
                             capture_output=True, text=True).stdout
    rooms = json.loads(listing)
    if levels:
        rooms = [r for r in rooms if r["level"] in levels]
    results = []
    for room in rooms:
        start = subprocess.run(["./labctl", "start", room["id"]], cwd=str(ROOT), env=ENV,
                               capture_output=True, text=True, timeout=180)
        lines = (start.stdout + start.stderr).strip().splitlines()
        results.append({"id": room["id"], "level": room["level"], "ok": start.returncode == 0,
                        "detail": lines[-1] if lines else ""})
        subprocess.run(["./labctl", "stop"], cwd=str(ROOT), env=ENV, capture_output=True, text=True)
        print("%-45s %s  %s" % (room["id"], "ok  " if start.returncode == 0 else "FAIL",
                                results[-1]["detail"][:90]))
    (ROOT / "tests" / "smoke-report.json").write_text(json.dumps(results, indent=2))
    bad = [r for r in results if not r["ok"]]
    print("\n%d/%d started" % (len(results) - len(bad), len(results)))
    for r in bad:
        print("  failed:", r["id"], "-", r["detail"][:120])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
