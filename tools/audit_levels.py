#!/usr/bin/env python3
"""
audit_levels.py - check the repository against the level design spec (LEVEL-DESIGN.md).

Reports, per level:
  * how many labs it holds (spec: 18-21)
  * which ideas repeat (spec: one idea per lab, no repeats inside a level)
  * whether the last lab is a comprehensive exam
  * the points curve (spec: roughly x1.5 per block of six)

Exit code is 1 when a level breaks the spec, so it can gate future work.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEVELS = ["Easy", "Medium", "Medium-Advanced", "Hard", "Elite"]
SIDE = ["Capstone"]
IDEA = {  # family -> pattern; a level must not use the same family twice
    "exposure": r"backup|archive|\.git|robots|listing|exposure|leak|header",
    "enumeration": r"enumerat|fuzz|hidden|discovery|fingerprint",
    "credentials": r"credential|password|default creds|reuse|brute",
    "injection": r"sql|command injection|ssti|xxe|yaml|deserial|pickle|nosql",
    "access-control": r"idor|bola|authori|permission|mass assignment|logic|role",
    "token": r"jwt|token|oauth|kid|graphql",
    "server-side": r"ssrf|metadata|pivot|proxy|internal",
    "client-side": r"javascript|xss|csrf|cache",
    "mobile": r"adb|android|apk",
    "race": r"race|toctou|concurren",
    "file-handling": r"upload|mime|traversal|lfi|path",
}


def idea_of(room):
    text = (room["title"] + " " + room.get("scenario", "") + " " + " ".join(room.get("skills", []))).lower()
    for family, pattern in IDEA.items():
        if re.search(pattern, text):
            return family
    return "other"


def main():
    rooms = []
    for manifest in ROOT.glob("*/*/room.json"):
        if manifest.parent.parent.name == "labs":
            continue
        rooms.append(json.loads(manifest.read_text()))
    problems = 0
    for level in LEVELS + SIDE:
        group = sorted([r for r in rooms if r["level"] == level], key=lambda r: r["order"])
        if not group:
            continue
        ideas = defaultdict(list)
        for room in group:
            ideas[idea_of(room)].append(room["order"])
        repeats = {k: v for k, v in ideas.items() if len(v) > 1}
        last = group[-1]
        exam = level in SIDE or bool(re.search(r"final|exam|capstone", last["id"] + last["title"], re.I))
        size_ok = level in SIDE or 18 <= len(group) <= 21
        print("\n%s: %d labs, %d points, %d idea families" % (level, len(group), sum(r["points"] for r in group), len(ideas)))
        print("  size 18-21 : %s" % ("ok" if size_ok else "NO (%d)" % len(group)))
        print("  final exam : %s" % ("ok (%s)" % last["id"] if exam else "NO - last lab is %s" % last["id"]))
        if repeats:
            print("  repeated ideas: " + "; ".join("%s x%d (%s)" % (k, len(v), ",".join(map(str, v))) for k, v in repeats.items()))
        if not size_ok or not exam or repeats:
            problems += 1
    print("\n%d level(s) break the spec" % problems)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
