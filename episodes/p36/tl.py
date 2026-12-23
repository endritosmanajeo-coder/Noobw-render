# tl.py (p36): the clock of the film -> build/timeline.json
import json
P = '/home/claude/p36'; V = json.load(open(P + '/build/voices.json'))['lines']; FPS = 24
PLAN = [('s0', 1.75, [('01', .12, None)]), ('s1', 3.3, [('02', .02, .06), ('03', None, .10)]), ('s2', 1.9, []), ('s3', 3.2, [('04', .52, None)]), ('s4', 1.15, []), ('s5', 3.1, [('05', .55, None)]), ('s6', 3.6, [('06', .62, .10), ('07', None, .12)]), ('s7', 1.05, []), ('s8', 2.0, [('08', .10, .22)]), ('s9', 3.3, [('09', .02, .05)]), ('s10', 1.35, [('10', .42, None)]), ('s11', 1.45, [])]
cuts, dur, lines, t = {}, {}, {}, 0.0
for name, d, ls in PLAN:
    e = 0.0
    for k, a, tail in ls: a = e if a is None else a; lines[k] = round(t + a, 4); e = a + V[k]['len'] + tail if tail is not None else e
    if ls and e > d: print(f'{name}: {d:.2f} -> {e:.2f} s for line {ls[-1][0]}'); d = e
    n = round(d * FPS); cuts[name] = round(t, 5); dur[name] = round(n / FPS, 5); t += n / FPS
json.dump(dict(end=round(t, 5), dur=dur, cuts=cuts, lines=lines, events={}), open(P + '/build/timeline.json', 'w'), indent=0); print('film', round(t, 2), 's', round(t * FPS), 'pictures;', ' '.join(f'{k}={v:.2f}' for k, v in dur.items()))
