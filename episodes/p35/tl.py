# tl.py (p35): the clock of the film -> build/timeline.json
import json
P = '/home/claude/p35'; V = json.load(open(P + '/build/voices.json'))['lines']; FPS = 24
PLAN = [('s0', 2.35, [('01', .22, .22)]), ('s1', 1.80, [('02', .05, .04)]), ('s2', 1.50, []), ('s3', 3.0, [('03', .24, .06), ('04', None, .08)]), ('s4', 1.35, []), ('s5', 3.5, [('05', .62, .10), ('06', None, .14)]), ('s6', 1.20, []), ('s7', 1.15, []), ('s8', 2.95, [('07', .22, .06)]), ('s9', 1.70, [('10', .02, None)]),
        ('s10', 1.15, []), ('s11', 2.7, [('08', .14, .10)]), ('s12', 2.45, [('09', .34, None)])]
cuts, dur, lines, t = {}, {}, {}, 0.0
for name, d, ls in PLAN:
    e = 0.0
    for k, a, tail in ls: a = e if a is None else a; lines[k] = round(t + a, 4); e = a + V[k]['len'] + tail if tail is not None else e
    if ls and e > d: print(f'{name}: {d:.2f} -> {e:.2f} s for line {ls[-1][0]}'); d = e
    n = round(d * FPS); cuts[name] = round(t, 5); dur[name] = round(n / FPS, 5); t += n / FPS
json.dump(dict(end=round(t, 5), dur=dur, cuts=cuts, lines=lines, events={}), open(P + '/build/timeline.json', 'w'), indent=0); print('film', round(t, 2), 's', round(t * FPS), 'pictures;', ' '.join(f'{k}={v:.2f}' for k, v in dur.items()))
