# tl.py (p34): the clock of the film -> build/timeline.json
import json
P = '/home/claude/p49'; V = json.load(open(P + '/build/voices.json'))['lines']; FPS = 24
PLAN = [('s0', 1.55, [('20', .02, None), ('21', .30, None)]), ('s1', 2.30, [('01', .22, None)]), ('s2', 1.35, [('02', .16, None)]), ('s3', 2.45, [('03', .06, .08), ('04', None, None)]), ('s4', 1.85, [('05', .02, None), ('22', 1.0, None)]), ('s5', 2.60, [('06', .18, None)]), ('s6', 1.25, [('07', .10, None)]), ('s7', 1.40, [('08', .42, None)]),
        ('s8', 3.05, [('09', .10, None)]), ('s9', 1.10, [('10', .08, None)]), ('s10', 1.60, [('11', .02, None)]), ('s11', 1.55, [('12', .0, None)]), ('s12', 2.10, [('13', .20, None)]), ('s13', 1.10, [('14', .28, None)]), ('s14', 1.75, [('15', .72, None)])]
cuts, dur, lines, t = {}, {}, {}, 0.0
for name, d, ls in PLAN:
    e = 0.0
    for k, a, tail in ls: a = e if a is None else a; lines[k] = round(t + a, 4); e = a + V[k]['len'] + tail if tail is not None else e
    if ls and e > d: print(f'{name}: {d:.2f} -> {e:.2f} s for line {ls[-1][0]}'); d = e
    n = round(d * FPS); cuts[name] = round(t, 5); dur[name] = round(n / FPS, 5); t += n / FPS
json.dump(dict(end=round(t, 5), dur=dur, cuts=cuts, lines=lines, events={}), open(P + '/build/timeline.json', 'w'), indent=0); print('film', round(t, 2), 's', round(t * FPS), 'pictures;', ' '.join(f'{k}={v:.2f}' for k, v in dur.items()))
