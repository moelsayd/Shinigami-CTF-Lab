#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
for f in .slides.pid .share.pid; do [ -f "$ROOM/$f" ] && kill $(cat "$ROOM/$f") 2>/dev/null; done
pkill -f "slides.py 14031" 2>/dev/null; pkill -f "share.py 14032" 2>/dev/null
rm -f "$ROOM"/.slides.pid "$ROOM"/.share.pid
echo "Room stopped."
