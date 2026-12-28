#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
for f in .store.pid .runner.pid .mirror.pid; do
    [ -f "$ROOM/$f" ] && kill $(cat "$ROOM/$f") 2>/dev/null
done
pkill -f "store.py 14001" 2>/dev/null; pkill -f "runner.py 14002" 2>/dev/null; pkill -f "mirror.py 14003" 2>/dev/null
rm -f "$ROOM"/.store.pid "$ROOM"/.runner.pid "$ROOM"/.mirror.pid
echo "Room stopped."
