#!/usr/bin/env bash
# One build command: the published archive never carries the private key or the
# hidden exam solution.
set -e
cd "$(dirname "$0")/../.."
OUT="${1:-/workspace/out/Shinigami-CTF-Labs.zip}"
rm -f "$OUT"
zip -rq "$OUT" v2 \
  -x '*/__pycache__/*' '*.pyc' '*/runtime/*' '*/device_root/*' \
     'v2/private/*' 'v2/tools/cert_private.json' 'v2/tools/cert_pubkey.json' \
     'v2/*/.flag' 'v2/*/*/.flag'
echo "built $OUT"
unzip -l "$OUT" | tail -2
