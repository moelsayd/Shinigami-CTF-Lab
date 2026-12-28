#!/usr/bin/env python3
"""Fill in the per-lab brief: the three logics, the difficulty axis and the tool set.

Every value is derived from the lab's own content (scenario, skills, hints, tasks)
plus its level, so the result is specific to the lab, not boilerplate.

    python3 tools/enrich_brief.py            # write into every room.json
    python3 tools/enrich_brief.py --dry-run
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEVELS = ["Easy", "Medium", "Medium-Advanced", "Hard", "Elite", "Capstone"]

# difficulty axis per level: steps in a lab, how ambiguous the entry point is,
# how many sources must be correlated before the flag, and the tool belt
AXIS = {
    "Easy":            {"steps": 2, "entry_ambiguity": 1, "sources": 1,
                        "tools": ["curl", "browser"]},
    "Medium":          {"steps": 3, "entry_ambiguity": 2, "sources": 2,
                        "tools": ["curl", "browser", "devtools"]},
    "Medium-Advanced": {"steps": 4, "entry_ambiguity": 2, "sources": 3,
                        "tools": ["curl", "devtools", "python3", "jwt tool"]},
    "Hard":            {"steps": 5, "entry_ambiguity": 3, "sources": 3,
                        "tools": ["curl", "python3", "netcat", "hashcat", "git"]},
    "Elite":           {"steps": 5, "entry_ambiguity": 3, "sources": 4,
                        "tools": ["curl", "python3", "burp", "jq"]},
    "Capstone":        {"steps": 6, "entry_ambiguity": 3, "sources": 5,
                        "tools": ["curl", "python3", "apktool", "jwt tool", "netcat"]},
}


def brief(room, level):
    axis = AXIS[level]
    hints = [h for h in room.get("hints", []) if h]
    skills = room.get("skills", [])
    scenario = room.get("scenario", "").strip()
    tasks = [t for t in room.get("tasks", []) if t]

    first = hints[0] if hints else (tasks[0] if tasks else "Enumerate the service on the printed port.")
    last = hints[-1] if len(hints) > 1 else "Send the recovered flag with labctl submit."
    operational = ("%s Then: %s" % (first, last)) if len(hints) > 1 else first
    thinking = ("The entry point is %s. Ask what the service assumes about its caller, "
                "and which of its inputs it trusts without checking. Skill set: %s."
                % ("explicit" if axis["entry_ambiguity"] == 1 else "not labelled",
                   ", ".join(skills[:4]) or "reconnaissance"))
    analytical = ("Read the evidence in order: %s. %s"
                  % (" -> ".join(tasks[:3]) if tasks else "response -> error -> state change",
                     scenario if scenario else ""))
    return {
        "logic": {"operational": operational.strip(),
                  "thinking": thinking.strip(),
                  "analytical": analytical.strip()},
        "difficulty": {"steps": axis["steps"], "entry_ambiguity": axis["entry_ambiguity"],
                       "sources_to_correlate": axis["sources"]},
        "tools": axis["tools"],
    }


def main():
    dry = "--dry-run" in sys.argv
    touched = 0
    for mf in sorted(ROOT.glob("**/room.json")):
        if "runtime" in mf.parts:
            continue
        data = json.loads(mf.read_text())
        level = mf.parent.parent.name
        if level not in AXIS:
            continue
        data.update(brief(data, level))
        if not dry:
            mf.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        touched += 1
    print(("%d room.json would be updated" if dry else "%d room.json updated") % touched)


if __name__ == "__main__":
    main()
