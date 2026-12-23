# strips.py: the important moments picture by picture. python3 strips.py out.jpg event:from:to:n ...
import sys, json, subprocess, os
TL = json.load(open('/home/claude/p37/build/timeline.json')); E, C, L = TL['events'], TL['cuts'], TL['lines']; K = list(C); q = []
for a in sys.argv[2:]:
    e, f, t, n = a.split(':'); i = None
    if '.' in e: e, i = e.split('.')
    T0 = E.get(e, L.get(e, C.get(e))); T0 = T0[int(i)] if isinstance(T0, list) else T0; n = int(n)
    for k in range(n): T = T0 + float(f) + (float(t) - float(f)) * k / (n - 1); s = [s for s in K if C[s] <= T + 1e-6][-1]; q.append(f'{s}:{T - C[s]:.3f}')
subprocess.run(['python3', '/home/claude/p37/shots.py', 'stills', ','.join(q), sys.argv[1], '170'], env={**os.environ, 'COLS': '10'})
