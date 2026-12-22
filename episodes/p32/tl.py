# tl.py: the clock of the film. Shots with their wished length; every line of speech has a place in its shot; a shot grows if its line needs more room. -> build/timeline.json
import json, sys
P = '/home/claude/p32'; V = json.load(open(P + '/build/voices.json'))['lines']; FPS = 24
#        shot  seconds   lines (line, start inside the shot or None = after the previous line + gap, quiet seconds behind it)
PLAN = [('s0', 2.40, [('01', .10, .02)]), ('s1', 2.45, [('02', .06, .10)]), ('s2', 3.00, [('03', .08, .22), ('04', None, .55)]), ('s3', 1.90, [('05', .16, .05)]), ('s4', 3.60, [('06', .22, .0)]), ('s5', 3.20, []), ('s6', 1.70, [('07', .16, .06)]), ('s7', 1.60, [('08', .16, .10)]),
        ('s8', 2.60, [('09', 1.05, .55)]), ('s9', 2.00, []), ('s10', 2.60, [('10', .62, .15)]), ('s11', 3.00, [('11', .12, .22)]), ('s12', 1.30, [('12', .10, .25)]), ('s13', 2.20, [('13', .06, .90)]), ('s14', 2.10, []), ('s15', 1.25, []), ('s16', 2.10, [('14', .35, .25)]), ('s17', 1.40, []),
        ('s18', 2.40, [('15', .45, .30)]), ('s19', 1.20, []), ('s20', 2.20, [('16', .06, .10)]), ('s21', 1.25, []), ('s22', 2.80, [('17', .52, 1.5)]), ('s23', 1.05, []), ('s24', 2.50, []), ('s25', 1.55, [('18', .10, .30)]), ('s26', 4.20, [('19', .10, .15), ('20', None, 1.35)])]
cuts, dur, lines, t = {}, {}, {}, 0.0
for name, d, ls in PLAN:
    e = 0.0
    for k, a, tail in ls: a = e if a is None else a; lines[k] = round(t + a, 4); e = a + V[k]['len'] + tail; 
    if ls and e > d: print(f'{name}: {d:.2f} -> {e:.2f} s for line {ls[-1][0]}'); d = e
    n = round(d * FPS); cuts[name] = round(t, 5); dur[name] = round(n / FPS, 5); t += n / FPS
ev = dict(); json.dump(dict(end=round(t, 5), dur=dur, cuts=cuts, lines=lines, events=ev), open(P + '/build/timeline.json', 'w'), indent=0); print('film', round(t, 2), 's', round(t * FPS), 'frames;', ' '.join(f'{k}={v:.2f}' for k, v in dur.items()))
