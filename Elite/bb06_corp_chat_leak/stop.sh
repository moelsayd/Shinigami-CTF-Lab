#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
for f in .chat.pid .vault.pid; do [ -f "$ROOM/$f" ] && kill $(cat "$ROOM/$f") 2>/dev/null; done
pkill -f "chat.py 14011" 2>/dev/null; pkill -f "vault.py 14012" 2>/dev/null
rm -f "$ROOM"/.chat.pid "$ROOM"/.vault.pid
echo "Room stopped."
