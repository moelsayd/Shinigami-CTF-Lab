#!/usr/bin/env bash
# pkill is optional on this device: labctl cleans room processes itself
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
pkill -f "reverse_proxy.py 11381" 2>/dev/null; pkill -f "mobile_api.py 11423" 2>/dev/null; pkill -f "internal_api.py 11507" 2>/dev/null; pkill -f "worker.py 11642" 2>/dev/null; pkill -f "monitoring.py 11739" 2>/dev/null
sleep 1
python3 reverse_proxy.py 11381 >/dev/null 2>&1 & echo $! > .proxy.pid
python3 mobile_api.py 11423 >/dev/null 2>&1 & echo $! > .mob.pid
python3 internal_api.py 11507 >/dev/null 2>&1 & echo $! > .int.pid
python3 worker.py 11642 >/dev/null 2>&1 & echo $! > .work.pid
python3 monitoring.py 11739 >/dev/null 2>&1 & echo $! > .mon.pid
sleep 2
curl -s http://127.0.0.1:11381/ | grep -q "EclipseCorp Portal" && echo "Room initialized. Discover the services."
