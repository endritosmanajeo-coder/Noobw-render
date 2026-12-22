# python3 strip.py OUTNAME STEP a,b [a,b ...]  -> small moving check: renders frame ranges tiny and lays them out in one picture (env COLS, W)
import sys, os, subprocess, glob, shutil, cv2, numpy as np, json
name, step = sys.argv[1], int(sys.argv[2]); P = '/home/claude/p33'; od = f'{P}/out/_{name}'; shutil.rmtree(od, ignore_errors=True); C = json.load(open(P + '/build/cuts.json')); fb = C['fb']
want = [f for r in sys.argv[3:] for f in range(int(r.split(',')[0]), int(r.split(',')[1]) + 1, step)]
e = dict(os.environ, PCT=os.environ.get('PCT', '30'), SPP='2', PRE='FAST', OUT='_' + name, LIST=','.join(map(str, want))); r = subprocess.run(['python3', 'shots.py', 'list'], cwd=P, env=e, capture_output=True, text=True)
err = [l for l in (r.stdout + r.stderr).splitlines() if ('Error' in l or 'Trace' in l or 'line ' in l) and 'CUEW' not in l]; print(*err[:8], sep='\n')
W = int(os.environ.get('W', 216)); H = W * 16 // 9; cols = int(os.environ.get('COLS', 9)); T = []
for f in want:
    im = cv2.imread(f'{od}/g_{f:04d}.jpg'); im = np.zeros((H, W, 3), np.uint8) if im is None else cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA); i = max(j for j in range(len(fb) - 1) if fb[j] <= f)
    cv2.putText(im, f"{C['names'][i]} {f / 24:.2f}", (4, 14), 0, .45, (0, 255, 255), 1, cv2.LINE_AA); T.append(im)
while len(T) % cols: T.append(np.zeros((H, W, 3), np.uint8))
cv2.imwrite(f'{P}/out/strip_{name}.jpg', np.vstack([np.hstack(T[i:i + cols]) for i in range(0, len(T), cols)]), [1, 87]); print('frames', len(want))
