# over.py: an overview of the whole film: python3 over.py A B n  -> shots A..B (numbers), n pictures each
import sys, subprocess, json, os
TL = json.load(open('/home/claude/p37/build/timeline.json')); K = list(TL['cuts']); a, b, n = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); q = ','.join(f"{k}:{TL['dur'][k] * (i + .5) / n if n > 1 else TL['dur'][k] * .6:.2f}" for k in K[a:b] for i in range(n))
subprocess.run(['python3', '/home/claude/p37/shots.py', 'stills', q, sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else '200'], env={**os.environ, 'COLS': '9'})
