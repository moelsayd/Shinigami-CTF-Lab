#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
for f in .bucket.pid .meta.pid; do [ -f "$ROOM/$f" ] && kill $(cat "$ROOM/$f") 2>/dev/null; done
pkill -f "bucket.py 14101" 2>/dev/null; pkill -f "metadata.py 14102" 2>/dev/null
rm -f "$ROOM"/.bucket.pid "$ROOM"/.meta.pid
echo "Room stopped."
