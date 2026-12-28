#!/usr/bin/env bash
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
rm -rf "$ROOM/home"
printf 'dev123\n' > "$ROOM/ssh_pass.txt"
python3 vault.py 12030 >/dev/null 2>&1 & echo $! > .vault.pid
sleep 1
pkill -f "python3 web_jwt.py 8101" 2>/dev/null
python3 web_jwt.py 8101 >/dev/null 2>&1 & echo $! > .web.pid
python3 realsh.py 12003 >/dev/null 2>&1 & echo $! > .shell.pid
sleep 2
if curl -s --connect-timeout 2 http://127.0.0.1:8101/ | grep -q "Employee Portal"; then
echo "Room initialized. Discover the services."
fi
