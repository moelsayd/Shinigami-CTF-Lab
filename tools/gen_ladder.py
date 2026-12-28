#!/usr/bin/env python3
"""Generate docs/LADDER.md from room.json: counts, points, exams, difficulty axis."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ORDER = ["Easy", "Medium", "Medium-Advanced", "Hard", "Elite"]
IDEAS = {
    "Easy": "enumeration, default creds, exposed files, LFI",
    "Medium": "JWT, SSRF, SQLi, upload, two-step chains",
    "Medium-Advanced": "logic flaws, NoSQLi, pivoting, blind inference, races",
    "Hard": "deserialisation, oracle, kid injection, multi-service pivots",
    "Elite": "no brief: stale trust, historical artifacts, tenant isolation, CI/CD, deception",
}


def collect():
    levels = {}
    for path in ROOT.glob("*/*/room.json"):
        d = json.loads(path.read_text())
        if d.get("hidden"):
            continue
        lvl = d.get("level", path.parent.parent.name)
        rec = levels.setdefault(lvl, [])
        rec.append(d)
    for lvl in levels:
        levels[lvl].sort(key=lambda r: r.get("order", 0))
    return levels


def main():
    levels = collect()
    lines = ["# سلم المستويات (Ladder)", "",
             "الملف ده بيتولد من `room.json` بـ`python3 tools/gen_ladder.py` - مفيش رقم مكتوب بالإيد.", ""]
    total_rooms = total_points = 0
    for lvl in ORDER:
        rooms = levels.get(lvl, [])
        if not rooms:
            continue
        pts = sum(int(r.get("points", 0)) for r in rooms)
        total_rooms += len(rooms)
        total_points += pts
        exam = rooms[-1]
        lines.append("## %s - %d لاب، %s نقطة" % (lvl, len(rooms), "{:,}".format(pts)))
        lines.append("")
        lines.append("- الأفكار: %s" % IDEAS.get(lvl, ""))
        lines.append("- الامتحان: `%s` (%s نقطة)" % (exam["id"], "{:,}".format(int(exam.get("points", 0)))))
        d = exam.get("difficulty") or {}
        lines.append("- محور الامتحان: خطوات %s، غموض المدخل %s، مصادر %s"
                     % (d.get("steps"), d.get("entry_ambiguity"), d.get("sources_to_correlate")))
        lines.append("")
        lines.append("| # | اللاب | النقط | الفكرة |")
        lines.append("|---|---|---|---|")
        for r in rooms:
            idea = (r.get("skills") or [""])[0]
            lines.append("| %s | %s | %s | %s |" % (r.get("order"), r["id"], "{:,}".format(int(r.get("points", 0))), idea))
        lines.append("")
    lines.insert(3, "**الإجمالي: %d لاب على %d مستويات، %s نقطة.**" % (total_rooms, len([l for l in ORDER if levels.get(l)]), "{:,}".format(total_points)))
    lines.insert(4, "")
    (ROOT / "docs" / "LADDER.md").write_text("\n".join(lines) + "\n")
    print("docs/LADDER.md: %d rooms, %d levels, %s points" % (total_rooms, len([l for l in ORDER if levels.get(l)]), "{:,}".format(total_points)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
