# tl.py (p34): the clock of the film -> build/timeline.json
import json
P = '/home/claude/p34'; V = json.load(open(P + '/build/voices.json'))['lines']; FPS = 24
PLAN = [('s0', 2.35, [('01', .04, .06)]), ('s1', 1.90, [('02', .70, None)]), ('s2', 2.40, [('03', .26, .02)]), ('s3', 1.17, []), ('s4', 2.50, [('04', .02, .06), ('05', None, .06)]), ('s5', 1.10, [('06', .0, None)]), ('s6', 1.55, [('07', .04, None)]), ('s6b', 1.05, []), ('s6c', 1.30, [('08', .04, None)]),
        ('s7', .85, []), ('s7b', 1.30, [('09', .06, None)]), ('s8', 3.40, [('10', .34, .04), ('11', None, .02)]), ('s9', 3.60, [('12', 1.14, None), ('13', 2.52, None)])]
cuts, dur, lines, t = {}, {}, {}, 0.0
for name, d, ls in PLAN:
    e = 0.0
    for k, a, tail in ls: a = e if a is None else a; lines[k] = round(t + a, 4); e = a + V[k]['len'] + tail if tail is not None else e
    if ls and e > d: print(f'{name}: {d:.2f} -> {e:.2f} s for line {ls[-1][0]}'); d = e
    n = round(d * FPS); cuts[name] = round(t, 5); dur[name] = round(n / FPS, 5); t += n / FPS
json.dump(dict(end=round(t, 5), dur=dur, cuts=cuts, lines=lines, events={}), open(P + '/build/timeline.json', 'w'), indent=0); print('film', round(t, 2), 's', round(t * FPS), 'pictures;', ' '.join(f'{k}={v:.2f}' for k, v in dur.items()))
