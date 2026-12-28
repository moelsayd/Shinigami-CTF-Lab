#!/usr/bin/env bash
# Shinigami Offensive Labs - launcher
# This is only a wrapper: the engine (labctl) owns progress, unlocks and rooms.
# It works from the folder it lives in, whatever that folder is called.

set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE" || exit 1

# python3 is the norm; some devices only have python
PY=""
for candidate in python3 python; do
    if command -v "$candidate" >/dev/null 2>&1; then
        if "$candidate" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' 2>/dev/null; then
            PY="$candidate"
            break
        fi
    fi
done

if [ -z "$PY" ]; then
    echo "Shinigami Offensive Labs needs Python 3.8 or newer."
    echo ""
    echo "On Termux run:"
    echo "  pkg update && pkg install python -y"
    echo ""
    echo "Then start again with: ./launcher.sh"
    exit 1
fi

if [ ! -f "$HERE/labctl" ]; then
    echo "labctl is missing from $HERE."
    echo "Unpack the whole zip again and run launcher.sh from inside that folder."
    exit 1
fi

exec "$PY" "$HERE/labctl" menu
