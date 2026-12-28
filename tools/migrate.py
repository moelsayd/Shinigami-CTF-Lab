#!/usr/bin/env python3
"""
migrate.py - turn the v1 room folders into v2 rooms with a manifest.

For every */roomN_* folder it:
  * reads points, ports, hints and tasks from the old scripts
  * pulls the shipped flag out of the files and replaces it with @@FLAG@@,
    so the repository stops containing real answers
  * notes the old flag only when it also lives inside a binary (sqlite / zip /
    apk), which is the one place a token cannot go - the engine swaps those
    bytes for the per-install flag at start
  * writes room.json, and deletes the old answer key, hints.txt, tasks.txt and
    submit_flag.sh (their content now lives in the manifest)

Run it once, from the repository root:  python3 tools/migrate.py
"""
import json
import re
import shutil
import sqlite3
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEVELS = ["Easy", "Medium", "Medium-Advanced", "Hard", "Elite", "Capstone"]
TEXT_SUFFIXES = {".py", ".sh", ".html", ".htm", ".js", ".css", ".txt", ".md", ".env",
                 ".conf", ".json", ".xml", ".yaml", ".yml", ".php", ".sql", ".log"}
DEFAULT_POINTS = {"Easy": 100, "Medium": 150, "Medium-Advanced": 250, "Hard": 500,
                  "Android-Exam": 1000, "Blackbox-Reality-Exam": 1500}
PORT_NAMES = {
    "web_server": "web", "web": "web", "login_server": "web", "api_server": "api",
    "internal_api": "api", "internal_admin": "api", "admin_api": "api",
    "deser_server": "deser", "ssh_sim": "ssh", "ssh_simulator": "ssh", "ssh_server": "ssh",
    "ssh_tar": "ssh", "tcp_server": "tcp", "oracle": "oracle", "padding_oracle": "oracle",
    "cache_server": "cache", "ws_server": "ws", "graphql_server": "graphql",
    "metadata_server": "metadata", "storage_server": "storage", "dev_server": "dev",
    "monitor_api": "monitor", "db_server": "db", "reverse_proxy": "proxy",
    "adb_sim": "adb", "adb_simulator": "adb", "secret_server": "secret",
    "jwt_server": "web", "blind_server": "web", "race_server": "web",
    "file_server": "web", "upload_server": "web", "logic_server": "web",
    "mass_server": "web", "combo_server": "web", "hint_server": "web",
    "header_server": "web", "lfi_server": "web", "service_server": "tcp",
    "vulnerable_server": "web", "neocorp_server": "web", "js_admin_server": "web",
    "jwt_boundary": "web", "shadow": "web", "web_main": "web", "web_jwt": "web",
    "web_vhost": "web", "web_ghost": "web", "web_oauth": "web", "web_logic": "web",
    "web_race": "web", "web_context": "web", "web_async": "web", "web_portal": "web",
    "web_server": "web", "xxe_server": "xxe", "yaml_server": "yaml",
    "container_server": "container", "api_internal": "api", "billing_service": "billing",
    "auth_service": "auth", "user_service": "users", "legacy_service": "legacy",
    "worker": "worker", "monitoring": "monitor", "transaction_worker": "worker",
    "async_worker": "worker", "service_a": "service-a", "service_b": "service-b",
    "mobile_api": "mobile", "graphql_main": "graphql", "main_server": "web",
    "dashboard_server": "web", "expansion_api": "web", "api": "api",
}


def readme_titles():
    titles = {}
    for line in (ROOT / "README.md").read_text().splitlines():
        parts = line.split("\t")
        if len(parts) >= 3 and parts[0].strip().isdigit():
            titles[int(parts[0])] = (parts[1].strip(), parts[2].strip())
    return titles


def find_flag(room):
    for name in ("flag.txt", "flag_final.txt", "final_flag.txt"):
        path = room / name
        if path.exists():
            text = path.read_text(errors="ignore").strip()
            if re.match(r"(THM|SHINIGAMI)\{", text):
                return text
    best = None
    for path in sorted(room.rglob("*.py")):
        text = path.read_text(errors="ignore")
        for match in re.finditer(r'^(FLAG[A-Z_]*)\s*=\s*"((?:THM|SHINIGAMI)\{[^}]*\})"', text, re.M):
            name, value = match.group(1), match.group(2)
            if name.endswith("FAKE") or "fake" in value:
                continue
            if name.endswith("REAL"):
                return value
            best = best or value
    if best:
        return best
    env = room / "target" / ".env"
    if env.exists():
        match = re.search(r"FLAG=((?:THM|SHINIGAMI)\{[^}]*\})", env.read_text(errors="ignore"))
        if match:
            return match.group(1)
    for path in sorted(room.rglob("*.db")):
        try:
            data = path.read_bytes()
        except OSError:
            continue
        for match in re.finditer(rb"(?:THM|SHINIGAMI)\{[a-zA-Z0-9_]{3,40}\}", data):
            value = match.group(0).decode()
            if "fake" not in value:
                return value
    return None


def find_ports(room):
    start = room / "start.sh"
    if not start.exists():
        return {}
    text = start.read_text(errors="ignore")
    ports = {}

    def add(key, port):
        if port in ports.values():
            return
        ports.setdefault(key, port)

    for match in re.finditer(r"PORT=(\d+)", text):
        add("web", int(match.group(1)))
    for match in re.finditer(r"python3\s+([\w./-]+)\.py\s+(\d+)", text):
        script, port = match.group(1), int(match.group(2))
        base = Path(script).stem
        add(PORT_NAMES.get(base, re.sub(r"[^a-z0-9]+", "-", base)), port)
    for match in re.finditer(r"(?:localhost|127\.0\.0\.1):(\d+)", text):
        add("web", int(match.group(1)))
    return ports


def find_points(room):
    submit = room / "submit_flag.sh"
    if submit.exists():
        match = re.search(r"\+(\d+)\s*points?", submit.read_text(errors="ignore"))
        if match:
            return int(match.group(1))
    return None


def parse_hints(room):
    path = room / "hints.txt"
    if not path.exists():
        return []
    hints = []
    for line in path.read_text(errors="ignore").splitlines():
        line = line.strip()
        if not line:
            continue
        line = re.sub(r"^\[Hint\s*\d+\]\s*", "", line)
        hints.append(line)
    return hints


def parse_tasks(room):
    path = room / "tasks.txt"
    if not path.exists():
        return []
    tasks = []
    for line in path.read_text(errors="ignore").splitlines():
        line = line.strip()
        if not line:
            continue
        line = re.sub(r"^\d+[).]\s*", "", line)
        tasks.append(line)
    return tasks


def text_files(room):
    for path in room.rglob("*"):
        if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES:
            yield path


def binary_holds_flag(room, flag):
    raw = flag.encode()
    hits = []
    for path in room.rglob("*"):
        if not path.is_file() or path.suffix.lower() in TEXT_SUFFIXES:
            continue
        try:
            data = path.read_bytes()
        except OSError:
            continue
        if raw in data:
            hits.append(str(path.relative_to(room)))
    return hits


def tokenise(room, flag, ports):
    """Replace the real flag with @@FLAG@@ and stale ports with @@PORT_x@@."""
    changed = []
    for path in text_files(room):
        try:
            text = path.read_text()
        except (UnicodeDecodeError, OSError):
            continue
        original = text
        if flag:
            text = text.replace(flag, "@@FLAG@@")
        if path.suffix.lower() in {".txt", ".md", ".html", ".htm", ".js", ".env", ".conf"}:
            for key, port in ports.items():
                token = "@@PORT_%s@@" % re.sub(r"\W", "_", key).upper()
                text = re.sub(r"(?<!\d)%d(?!\d)" % port, token, text)
            text = re.sub(r"(?:localhost|127\.0\.0\.1):(\d{2,5})",
                          lambda m: "localhost:" + ("@@PORT_%s@@" % re.sub(r"\W", "_", next(iter(ports))).upper()
                                                    if ports else m.group(1)), text)
        if text != original:
            path.write_text(text)
            changed.append(str(path.relative_to(room)))
    return changed


def migrate_room(room, titles):
    number = int(re.match(r"room(\d+)", room.name).group(1))
    level = room.parent.name
    title, focus = titles.get(number, (room.name, ""))
    ports = find_ports(room)
    flag = find_flag(room)
    points = find_points(room) or DEFAULT_POINTS.get(level, 100)
    hints = parse_hints(room)
    tasks = parse_tasks(room)
    tokenise(room, flag, ports)
    binaries = binary_holds_flag(room, flag) if flag else []

    manifest = {
        "id": room.name,
        "title": title,
        "level": level,
        "order": number,
        "points": points,
        "type": "legacy",
        "scenario": focus,
        "skills": [s.strip() for s in re.split(r"[,/&]", focus) if s.strip()][:6],
        "ports": ports,
        "health": [{"port": key} for key in ports],
        "hints": hints,
        "hint_penalty": 10,
        "tasks": tasks,
    }
    if flag:
        manifest["flag_len"] = len(flag)
        if binaries:
            manifest["legacy_flag"] = flag
            manifest["binary_flags"] = binaries
    (room / "room.json").write_text(json.dumps(manifest, indent=2) + "\n")

    for junk in ("flag.txt", "flag_final.txt", "final_flag.txt", "submit_flag.sh",
                 "hints.txt", "tasks.txt", "server.log"):
        path = room / junk
        if path.exists():
            path.unlink()
    for pid in room.glob("*.pid"):
        pid.unlink()
    return manifest, flag


def main():
    titles = readme_titles()
    rows = []
    for level in LEVELS:
        for room in sorted((ROOT / level).glob("room*")):
            if not room.is_dir():
                continue
            manifest, flag = migrate_room(room, titles)
            rows.append((room, manifest, flag))

    print("%-52s %-6s %-4s %-28s %s" % ("room", "points", "flag", "ports", "notes"))
    seen_ports = {}
    problems = []
    for room, manifest, flag in rows:
        notes = []
        if not flag:
            notes.append("NO FLAG FOUND")
        if not manifest["ports"]:
            notes.append("no ports")
        if not manifest["hints"]:
            notes.append("no hints")
        start = room / "start.sh"
        if not start.exists() or start.stat().st_size == 0:
            notes.append("EMPTY start.sh")
        if not (room / "stop.sh").exists():
            notes.append("no stop.sh")
        if "legacy_flag" in manifest:
            notes.append("binary flag: " + ",".join(manifest["binary_flags"]))
        for key, port in manifest["ports"].items():
            seen_ports.setdefault(port, []).append(room.name)
        print("%-52s %-6s %-4s %-28s %s" % (
            room.relative_to(ROOT), manifest["points"], "yes" if flag else "no",
            ",".join("%s=%s" % kv for kv in manifest["ports"].items()), "; ".join(notes)))
        if notes:
            problems.append((room.name, notes))
    print("\nport collisions (two rooms that used the same fixed port):")
    for port, rooms in sorted(seen_ports.items()):
        if len(rooms) > 1:
            print("  %s: %s" % (port, ", ".join(rooms)))
    print("\n%d rooms migrated, %d with notes" % (len(rows), len(problems)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
