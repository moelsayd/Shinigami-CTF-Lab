#!/usr/bin/env bash
# pkill is optional on this device: labctl cleans room processes itself
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
pkill -f "store.py 14001" 2>/dev/null; pkill -f "runner.py 14002" 2>/dev/null; pkill -f "mirror.py 14003" 2>/dev/null
sleep 1
python3 store.py 14001 >/dev/null 2>&1 & echo $! > .store.pid
python3 runner.py 14002 >/dev/null 2>&1 & echo $! > .runner.pid
python3 mirror.py 14003 >/dev/null 2>&1 & echo $! > .mirror.pid
sleep 2
curl -s http://127.0.0.1:14001/ | grep -q "Artifact Store" && echo "Room initialized. Discover the services."
