#!/usr/bin/env bash
# pkill is optional on this device: labctl cleans room processes itself
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
pkill -f "web_portal.py 11201" 2>/dev/null
pkill -f "adb_sim.py 11222" 2>/dev/null
pkill -f "monitoring.py 11233" 2>/dev/null
sleep 1
python3 web_portal.py 11201 >/dev/null 2>&1 & echo $! > .portal.pid
mkdir -p device_root/data/system
cp flag_seed.txt device_root/data/system/flag.txt && rm -f flag_seed.txt
python3 adb_sim.py 11222 >/dev/null 2>&1 & echo $! > .adb.pid
python3 monitoring.py 11233 >/dev/null 2>&1 & echo $! > .mon.pid
sleep 2
curl -s http://127.0.0.1:11201/ | grep -q "MobileCorp Portal" && echo "Room initialized. Discover the services."
