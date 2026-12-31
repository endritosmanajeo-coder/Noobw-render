# tl56.py : the timeline of WHICH ONE IS YOUR MOM, everything hangs on the length of the spoken lines
import json, os
P = '/home/claude/p56'; J = json.load(open(P + '/build/voices.json'))['lines'] if os.path.exists(P + '/build/voices.json') else {}
EST = {'01': 1.9, '02': 1.8, '03': 1.0, '04': 1.7, '05': 1.2, '06': 2.2, '07': .7, '08': 1.6, '09': 1.6, '10': 2.6, '11': 1.2, '12': 1.6, '13': 1.9, '14': 1.3, '15': 1.2, '16': 1.5}
L = lambda k: J[k]['len'] if k in J else EST[k]
C, N, t = {}, {}, 0.0
def shot(n, d, **ln):
    """ln: line = seconds after the cut"""
    global t
    C[n] = round(t, 3); [N.__setitem__(k[1:], round(t + v, 3)) for k, v in ln.items()]; t += d
shot('s0', .16 + L('01') + .02 + L('02') + .10, l01=.16, l02=.16 + L('01') + .02)
shot('s1', .18 + L('03') + .26, l03=.18)
shot('s2', .12 + L('04') + .14, l04=.12)
shot('s3', .20 + L('05') + .48, l05=.20)
shot('s4', .20 + L('06') + .18, l06=.20)
shot('s5', 1.95)
shot('s6', .06 + L('07') + .30, l07=.06)
shot('s7', .12 + L('08') + .04, l08=.12)
shot('s8', 2.10)
shot('s9', .26 + L('09') + .06, l09=.26)
shot('s10', 1.30)
shot('s15', 1.70)
shot('s11', 3.25 + 1.50 + 3.89 + .06 - (1.50 + 3.17 + .06))
shot('s12', 1.50 + 3.17 + .06, l10=1.50)
shot('s13', .65 + L('11') + .30, l11=.65)
shot('s14', .85 + L('12') + .62, l12=.85)
shot('s16', .75 + L('13') + .30, l13=.75)
shot('s17', .12 + L('14') + .16 + L('15') + .26, l14=.12, l15=.12 + L('14') + .16)
shot('s18', .40 + L('16') + .06, l16=.40)
shot('s19', 1.20)
shot('s20', 1.50)
shot('s21', 1.70)
shot('s22', .95)
k = list(C); json.dump(dict(cuts=C, lines=N, end=round(t, 3), dur={n: round((C[k[i + 1]] if i + 1 < len(k) else t) - C[n], 3) for i, n in enumerate(k)}), open(P + '/build/timeline.json', 'w'), indent=0)
print('end', round(t, 2), 'pictures', round(t * 24)); print([(n, C[n], round((C[k[i + 1]] if i + 1 < len(k) else t) - C[n], 2)) for i, n in enumerate(k)])
