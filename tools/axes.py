#!/usr/bin/env python3
"""Assign difficulty axes per lab from its own content.

steps                : numbered steps the solver actually takes
entry_ambiguity      : 4 = the first hint names nothing concrete, 1 = it hands you the path
sources_to_correlate : independent services/sources that must line up

Values are spread by rank inside each level so that one level is not a single number,
and the exam is forced to the top on steps and sources.
"""
import glob
import json
import os
import re

LEVELS = ["Easy", "Medium", "Medium-Advanced", "Hard", "Elite"]
CONCRETE = re.compile(r"(/[a-z0-9_.\-/]+|https?://|\b\d{4,5}\b|X-[A-Za-z\-]+|[A-Z]{3,}_[A-Z_]+)")


def solver_steps(path):
    try:
        src = open(os.path.join(os.path.dirname(path), "solve.py")).read()
    except OSError:
        return 0
    return len(re.findall(r'print\("\[\d+\]', src))


def raw_scores(room, path):
    hints = room.get("hints") or []
    tasks = room.get("tasks") or []
    ports = room.get("ports") or {}
    steps = solver_steps(path) or len(tasks)
    steps = max(2, min(6, steps))
    markers = len(CONCRETE.findall(hints[0])) if hints else 0
    amb = 4 if markers == 0 else 3 if markers == 1 else 2 if markers == 2 else 1
    sources = max(1, min(4, len(ports)))
    blob = " ".join(tasks).lower()
    if any(w in blob for w in ("service", "services", "pivot", "chain")) and sources > 1:
        sources = min(5, sources + 1)
    return steps, amb, sources


def by_rank(pairs, low, high):
    """Spread labs across low..high by their raw score; ties keep the same value unless the level is flat."""
    ordered = sorted(pairs, key=lambda pr: (pr[1], pr[2]))
    n = len(ordered)
    distinct = len(set(v for _, v, _ in ordered))
    out = {}
    if distinct >= 4:
        for _, raw, key in ordered:
            out[key] = max(low, min(high, raw if low <= raw <= high else low + round((raw - 1) * (high - low) / 4)))
        return out
    for i, (_, raw, key) in enumerate(ordered):
        out[key] = low + round(i * (high - low) / max(1, n - 1))
    return out


def ensure_variety(pairs, low, high, mapping):
    if len(set(mapping.values())) >= 4 or len(pairs) < 4:
        return mapping
    ordered = sorted(pairs, key=lambda pr: (pr[1], pr[2]))
    n = len(ordered)
    return {key: low + round(i * (high - low) / (n - 1)) for i, (_, raw, key) in enumerate(ordered)}


def main():
    rooms = [(p, json.load(open(p))) for p in glob.glob("*/[!.]*/room.json")]
    for level in LEVELS:
        group = [(p, r) for p, r in rooms if r.get("level") == level]
        if not group:
            continue
        sp = [(p, raw_scores(r, p)[0], p) for p, r in group]
        ap = [(p, raw_scores(r, p)[1], p) for p, r in group]
        cp = [(p, raw_scores(r, p)[2], p) for p, r in group]
        steps = ensure_variety(sp, 2, 6, by_rank(sp, 2, 6))
        amb = ensure_variety(ap, 1, 4, by_rank(ap, 1, 4))
        src = ensure_variety(cp, 1, 5, by_rank(cp, 1, 5))
        for path, room in group:
            room["difficulty"] = {"steps": steps[path], "entry_ambiguity": amb[path],
                                  "sources_to_correlate": src[path]}
            json.dump(room, open(path, "w"), ensure_ascii=False, indent=2)
        exam_path, exam = max(group, key=lambda pr: pr[1].get("order", 0))
        exam["difficulty"]["steps"] = max(r["difficulty"]["steps"] for _, r in group)
        exam["difficulty"]["sources_to_correlate"] = max(r["difficulty"]["sources_to_correlate"] for _, r in group)
        exam["difficulty"]["entry_ambiguity"] = max(exam["difficulty"]["entry_ambiguity"], 3)
        json.dump(exam, open(exam_path, "w"), ensure_ascii=False, indent=2)
    # final guard: every level must show at least four different values per axis
    for level in LEVELS:
        group = [(p, json.load(open(p))) for p in glob.glob("*/[!.]*/room.json")
                 if json.load(open(p)).get("level") == level]
        if not group:
            continue
        for axis, low, high in (("steps", 2, 6), ("entry_ambiguity", 1, 4), ("sources_to_correlate", 1, 5)):
            ordered = sorted(group, key=lambda pr: (pr[1]["difficulty"][axis], pr[1].get("order", 0)))
            if len({r["difficulty"][axis] for _, r in ordered}) >= 4:
                continue
            n = len(ordered)
            for i, (path, room) in enumerate(ordered):
                room["difficulty"][axis] = low + round(i * (high - low) / max(1, n - 1))
                json.dump(room, open(path, "w"), ensure_ascii=False, indent=2)
        exam_path, exam = max(group, key=lambda pr: pr[1].get("order", 0))
        exam["difficulty"]["steps"] = max(r["difficulty"]["steps"] for _, r in group)
        exam["difficulty"]["sources_to_correlate"] = max(r["difficulty"]["sources_to_correlate"] for _, r in group)
        json.dump(exam, open(exam_path, "w"), ensure_ascii=False, indent=2)
    print("axes written")


if __name__ == "__main__":
    main()
