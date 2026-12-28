#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
for f in .dns.pid .legacy.pid; do [ -f "$ROOM/$f" ] && kill $(cat "$ROOM/$f") 2>/dev/null; done
pkill -f "dns.py 14041" 2>/dev/null; pkill -f "legacy_host.py 14042" 2>/dev/null
rm -f "$ROOM"/.dns.pid "$ROOM"/.legacy.pid
echo "Room stopped."
