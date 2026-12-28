#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
pkill -f "bucket.py 14101" 2>/dev/null; pkill -f "metadata.py 14102" 2>/dev/null
sleep 1
python3 bucket.py 14101 >/dev/null 2>&1 & echo $! > .bucket.pid
python3 metadata.py 14102 >/dev/null 2>&1 & echo $! > .meta.pid
sleep 2
curl -s http://127.0.0.1:14101/ | grep -q "corp-static-site" && echo "Room initialized. Discover the services."
