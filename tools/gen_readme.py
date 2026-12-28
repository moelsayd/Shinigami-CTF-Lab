#!/usr/bin/env python3
"""Generate the levels block in README.md (and the count line) from room.json.

Run after adding, moving or retiring a lab:  python3 tools/gen_readme.py
The numbers in the README are never typed by hand; they are computed here.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ORDER = ["Easy", "Medium", "Medium-Advanced", "Hard", "Elite"]
TRAINS = {
    "Easy": "enumeration, default creds, LFI, exposed files",
    "Medium": "JWT, SSRF, SQLi, upload, chaining",
    "Medium-Advanced": "logic flaws, NoSQLi, pivoting, blind inference, races",
    "Hard": "enterprise ambiguity, desync, deserialisation, kid injection",
    "Elite": "GraphQL authz bypass, TOCTOU race, blind inference",
    "Elite": "no brief: CI/CD, chat leaks, recon, tenant isolation, identity, network, defense ops",
}
START, END = "<!-- LEVELS:START -->", "<!-- LEVELS:END -->"


def collect():
    levels = {}
    for path in ROOT.glob("*/*/room.json"):
        data = json.loads(path.read_text())
        if data.get("hidden"):
            continue
        lvl = data.get("level", path.parent.parent.name)
        rec = levels.setdefault(lvl, {"rooms": 0, "points": 0, "exams": [], "last": None})
        rec["rooms"] += 1
        rec["points"] += int(data.get("points", 0))
        # the exam is the last room of the level, by its own order field
        order = int(data.get("order", 0))
        if rec["last"] is None or order >= rec["last"][0]:
            rec["last"] = (order, data["id"])
    return levels


def render(levels):
    total_rooms = sum(v["rooms"] for v in levels.values())
    total_points = sum(v["points"] for v in levels.values())
    rows = ["| Level | Rooms | Points | Exam | What it trains |", "|---|---|---|---|---|"]
    for name in ORDER:
        if name not in levels:
            continue
        v = levels[name]
        exam = v["last"][1] if v["last"] else "—"
        rows.append("| %s | %d | %s | %s | %s |" % (name, v["rooms"], "{:,}".format(v["points"]), exam, TRAINS.get(name, "")))
    rows.append("| **total** | **%d** | **%s** | | |" % (total_rooms, "{:,}".format(total_points)))
    return "\n".join(rows), total_rooms, len(levels)


def main():
    levels = collect()
    table, rooms, nlevels = render(levels)
    readme = ROOT / "README.md"
    text = readme.read_text()
    if START not in text or END not in text:
        print("README.md is missing the %s / %s markers" % (START, END))
        return 1
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    block = "%s\n%s\n%s" % (START, table, END)
    text = head + block + tail
    words = {5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}
    line = "%d rooms on %s levels:" % (rooms, words.get(nlevels, str(nlevels)))
    text, n = re.subn(r"\d+ rooms on \w+ levels:", line, text, count=1)
    if not n:
        raise SystemExit("README.md has no 'N rooms on M levels:' line to update")
    readme.write_text(text)
    print("README.md: %d rooms on %d levels, %s points" % (rooms, nlevels, "{:,}".format(sum(v["points"] for v in levels.values()))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
