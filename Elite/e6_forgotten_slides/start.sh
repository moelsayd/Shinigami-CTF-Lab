#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
pkill -f "slides.py 14031" 2>/dev/null; pkill -f "share.py 14032" 2>/dev/null
sleep 1
python3 slides.py 14031 >/dev/null 2>&1 & echo $! > .slides.pid
python3 share.py 14032 >/dev/null 2>&1 & echo $! > .share.pid
sleep 2
curl -s http://127.0.0.1:14031/ | grep -q "Deck Archive" && echo "Room initialized. Discover the services."
