#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
pkill -f "chat.py 14011" 2>/dev/null; pkill -f "vault.py 14012" 2>/dev/null
sleep 1
python3 chat.py 14011 >/dev/null 2>&1 & echo $! > .chat.pid
python3 vault.py 14012 >/dev/null 2>&1 & echo $! > .vault.pid
sleep 2
curl -s http://127.0.0.1:14011/ | grep -q "CorpChat" && echo "Room initialized. Discover the services."
