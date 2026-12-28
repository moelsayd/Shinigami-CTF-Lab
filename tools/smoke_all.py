# -*- coding: utf-8 -*-
"""Start every room through the engine and record whether it comes up."""
import json
import os
import subprocess
import sys
import time

root = '/workspace/labs/v2'
out = '/workspace/out/smoke-p0.json'
lo, hi = int(sys.argv[1]), int(sys.argv[2])

rooms = []
for dirpath, dirnames, filenames in os.walk(root):
    if 'room.json' in filenames:
        j = json.load(open(os.path.join(dirpath, 'room.json')))
        rooms.append((j['order'], j['id']))
rooms.sort()
todo = [r for r in rooms if lo <= r[0] <= hi]

results = json.load(open(out)) if os.path.exists(out) else {}
env = dict(os.environ, LABS_NO_GATE='1')
for order, rid in todo:
    t0 = time.time()
    try:
        p = subprocess.run(['python3', 'labctl', 'start', rid], cwd=root, env=env,
                           capture_output=True, text=True, timeout=90)
        out_text = (p.stdout or '') + (p.stderr or '')
        ok = p.returncode == 0 and 'running:' in out_text
    except subprocess.TimeoutExpired:
        out_text, ok = 'runner timeout 90s', False
    results[rid] = {
        'order': order,
        'ok': ok,
        'seconds': round(time.time() - t0, 1),
        'detail': ' | '.join(l.strip() for l in out_text.strip().splitlines()[-3:]),
    }
    print('%-34s %s %4.1fs' % (rid, 'OK ' if ok else 'FAIL', results[rid]['seconds']), flush=True)
    json.dump(results, open(out, 'w'), ensure_ascii=False, indent=1)
subprocess.run(['python3', 'labctl', 'stop'], cwd=root, env=env, capture_output=True)
done = sum(1 for v in results.values() if v['ok'])
print('chunk done: %d/%d in this run, %d/%d ok overall' % (len(todo), len(todo), done, len(results)))
