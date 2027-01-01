# tl57.py : the timeline of DON'T BLINK
import json, os
P = '/home/claude/p57'; J = json.load(open(P + '/build/voices.json'))['lines']; L = lambda k: J[k]['len']; W = lambda k, i: J[k]['words'][i]['start']
C, N, t = {}, {}, 0.0
def shot(n, d, **ln):
    global t
    C[n] = round(t, 3); [N.__setitem__(k[1:], round(t + v, 3)) for k, v in ln.items()]; t += d
half = W('02', 3) - .10                                                                    # 'when you blink' comes over the hallway again
shot('s0', .28 + L('01') + .30, l01=.28)
shot('s1', .10 + half, l02=.10)
shot('sb', L('02') - half + .42)
shot('s2', 2.15, l03=.62)
shot('s3', 1.75)
shot('s4', 1.15 + L('04') + .10, l04=1.15)
shot('s5', .28 + L('05') + .45, l05=.28)
shot('s6', 1.60, l06=.72)
shot('s7', 1.55)
shot('s8', 2.70)
shot('s9', 2.05, l07=.30)
shot('s10', 1.05 + L('08') + .30, l08=1.05)
shot('s11', 3.35, l09=.62)
k = list(C); json.dump(dict(cuts=C, lines=N, end=round(t, 3), dur={n: round((C[k[i + 1]] if i + 1 < len(k) else t) - C[n], 3) for i, n in enumerate(k)}, blinks=[C['s2'], C['s4'], C['s10']]), open(P + '/build/timeline.json', 'w'), indent=0)
print('end', round(t, 2), 'pictures', round(t * 24)); print([(n, C[n], round((C[k[i + 1]] if i + 1 < len(k) else t) - C[n], 2)) for i, n in enumerate(k)]); print(N)
