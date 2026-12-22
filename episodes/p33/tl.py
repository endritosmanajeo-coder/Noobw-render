# tl.py (p33): the clock of the film. A shot grows if its line needs more room. -> build/timeline.json
import json
P = '/home/claude/p33'; V = json.load(open(P + '/build/voices.json'))['lines']; FPS = 24
PLAN = [('s0', 2.25, [('01', .02, .0)]), ('s1', 2.20, [('02', .08, .34)]), ('s2', 1.08, [('03', .02, None)]), ('s3', 1.25, []), ('s4', 1.46, [('04', .39, .0)]), ('s5', 2.92, []), ('s6', .92, []), ('s7', 1.33, [('05', .10, None)]), ('s8', .92, []), ('s9', 2.30, [('06', .74, .02)]),
        ('ma', 1.90, [('13', .04, .08), ('09', None, .0)]), ('mb', 1.25, []), ('mc', 3.00, [('10', .0, .10), ('11', None, .36)]), ('md', .83, [('12', .20, .10)]), ('s10', 1.08, [('07', .02, .0)]), ('s11', .92, [])]
cuts, dur, lines, t = {}, {}, {}, 0.0
for name, d, ls in PLAN:
    e = 0.0
    for k, a, tail in ls:
        a = e if a is None else a; lines[k] = round(t + a, 4); e = a + V[k]['len'] + tail if tail is not None else 0
    if ls and e > d: print(f'{name}: {d:.2f} -> {e:.2f} s for line {ls[-1][0]}'); d = e
    n = round(d * FPS); cuts[name] = round(t, 5); dur[name] = round(n / FPS, 5); t += n / FPS
json.dump(dict(end=round(t, 5), dur=dur, cuts=cuts, lines=lines, events={}), open(P + '/build/timeline.json', 'w'), indent=0); print('film', round(t, 2), 's', round(t * FPS), 'pictures;', ' '.join(f'{k}={v:.2f}' for k, v in dur.items()))
