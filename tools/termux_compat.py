#!/usr/bin/env python3
"""Termux compatibility check for every lab.

    python3 tools/termux_compat.py          # report, exit 1 on any violation
    python3 tools/termux_compat.py --json   # machine readable

Termux is a phone with no root by default: its prefix is
/data/data/com.termux/files/usr, there is no /usr/bin, no sudo, no systemd, and
only the packages the user installed exist. A lab that hardcodes a desktop path
or a tool Termux does not ship breaks for the person running it on a phone.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# interpreters and tools that exist in a default Termux install
SAFE_TOOLS = {
    "python3", "python", "bash", "sh", "curl", "wget", "git", "grep", "sed", "awk",
    "cat", "ls", "cp", "mv", "rm", "mkdir", "chmod", "chown", "find", "xargs", "head",
    "tail", "sort", "uniq", "cut", "tr", "tee", "printf", "echo", "sleep", "kill",
    "ps", "env", "base64", "xxd", "hexdump", "openssl", "nc", "netcat", "ssh", "scp",
    "tar", "zip", "unzip", "sqlite3", "jq", "dig", "nslookup", "ping", "whoami", "id",
    "date", "stat", "file", "diff", "wc", "which", "command", "true", "false", "test",
}
# tools people commonly assume are installed but are not (or are not usable as written)
NOT_DEFAULT = {
    "hashcat": "install with `pkg install hashcat`, or crack offline with python",
    "john": "not packaged; use python or hashcat",
    "nmap": "install with `pkg install nmap`",
    "gobuster": "not packaged; use curl + a wordlist",
    "ffuf": "not packaged; use curl + a wordlist",
    "sqlmap": "not packaged; write the request with python",
    "sudo": "Termux has no sudo and no root by default",
    "systemctl": "Termux has no systemd",
    "service": "Termux has no init system",
    "lsof": "not packaged; read /proc/net/tcp",
    "netstat": "not packaged; read /proc/net/tcp",
    "docker": "not available on a phone",
    "node": "only if the user installed it; python3 is the portable choice",
    "nc -e": "netcat in Termux has no -e",
}
PATH_PATTERNS = [
    (re.compile(r"/usr/bin/(?!env\b)"), "hardcoded /usr/bin path (Termux has no /usr/bin)"),
    (re.compile(r"/usr/local/"), "hardcoded /usr/local path"),
    (re.compile(r"^#!/(?:bin|usr/bin)/(?:bash|sh)\b"), "absolute shebang; use #!/usr/bin/env"),
]
BASHISMS = [
    (re.compile(r"\[\["), "[[ ]] needs bash; use [ ] in sh scripts"),
    (re.compile(r"\bfunction\s+\w+\s*\(\s*\)"), "bash function keyword"),
]
HOST_CALL = re.compile(r"shell\s*=\s*True|os\.system\(|subprocess\.(?:run|call|check_output|Popen)\(")
SEGMENT = re.compile(r"(?:^|[|;&])\s*(?:env\s+\w+=\S+\s+)*([A-Za-z_][\w.-]*)")


def commands_in(text):
    """Every command word the host would actually run, from sh files and subprocess calls."""
    found = []
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if HOST_CALL.search(line):
            for literal in re.findall(r'"([^"]*)"|\'([^\']*)\'', line):
                payload = "".join(literal)
                for m in SEGMENT.finditer(payload):
                    found.append((lineno, m.group(1)))
            continue
        if not line.startswith((" ", "\t")):
            for m in SEGMENT.finditer(stripped):
                found.append((lineno, m.group(1)))
    return found


def strip_prose(text):
    """Docstrings and comments are not executed, so they cannot break a phone."""
    text = re.sub('"""(?:.|\n)*?"""', "", text)
    text = re.sub("'''(?:.|\\n)*?'''", "", text)
    return "\n".join(line for line in text.splitlines() if not line.strip().startswith("#"))


def scan_text(path, text):
    out = []
    text = strip_prose(text)
    for pattern, why in PATH_PATTERNS:
        for m in pattern.finditer(text):
            line = text[:m.start()].count("\n") + 1
            source_line = text.splitlines()[line - 1] if line - 1 < len(text.splitlines()) else ""
            if "sendall(" in source_line or "echo " in source_line:
                continue  # device-side text, not a host path
            out.append("%s:%d %s" % (path, line, why))
    if path.suffix == ".sh":
        for pattern, why in BASHISMS:
            if pattern.search(text):
                out.append("%s %s" % (path, why))
    known = SAFE_TOOLS | set(NOT_DEFAULT)
    for lineno, word in commands_in(text):
        if word in NOT_DEFAULT and word in known:
            out.append("%s:%d runs `%s`: %s" % (path, lineno, word, NOT_DEFAULT[word]))
    return out


def main():
    violations = []
    for path in sorted(ROOT.glob("**/*")):
        if "runtime" in path.parts or "__pycache__" in path.parts:
            continue
        if path.suffix not in (".py", ".sh"):
            continue
        if path.parts[0] in ("tests",):
            continue
        if path.name == "termux_compat.py":
            continue
        try:
            text = path.read_text()
        except (OSError, UnicodeDecodeError):
            continue
        rel = path.relative_to(ROOT)
        violations += scan_text(rel, text)
    # the tools a room advertises must be reachable on a phone
    for mf in ROOT.glob("**/room.json"):
        if "runtime" in mf.parts:
            continue
        data = json.loads(mf.read_text())
        for tool in data.get("tools", []):
            base = tool.split()[0]
            if base in NOT_DEFAULT:
                violations.append("%s: tools lists `%s` - %s"
                                  % (mf.relative_to(ROOT), tool, NOT_DEFAULT[base]))
    if "--json" in sys.argv:
        print(json.dumps({"violations": violations}, indent=2, ensure_ascii=False))
    else:
        for v in violations:
            print(v)
        print("\n%d Termux violation(s)" % len(violations))
    sys.exit(1 if violations else 0)


if __name__ == "__main__":
    main()
