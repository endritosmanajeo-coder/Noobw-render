# say2.py: the narrator again, now always with the same voice. python3 say2.py REFTAKE seed name1 name2 ...
import sys, time, os; _a = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, '/home/claude/bl')
import soundfile as sf, say as SY, fixvoice as FV
TX = {i: t for i, h, t in SY.P_}; ref, seed = _a[0], int(_a[1]); names = _a[2:] or list(TX); t0 = time.time()
try: open('/proc/self/oom_score_adj', 'w').write('900')
except Exception: pass
f = FV.Fix(f'v/take_{ref}.wav', TX[ref.split('_')[0]]); print('loaded', round(time.time() - t0), 's', flush=True)
for n in names:
    o = f'v/take_{n}_{seed}.wav'
    if os.path.exists(o): continue
    t1 = time.time(); x, sr = f.say(TX[n], seed=seed * 100 + int(n[1:])); sf.write(o, x, sr); print('made', n, seed, round(len(x) / sr, 2), 's in', round(time.time() - t1), 's', flush=True)
print('ALLDONE')
