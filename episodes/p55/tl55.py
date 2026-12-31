# tl55.py : the timeline of ONE IS MISSING, everything hangs on the length of the spoken lines
import json, os
P = '/home/claude/p55'; J = json.load(open(P + '/build/voices.json'))['lines'] if os.path.exists(P + '/build/voices.json') else {}
EST = {'01': 2.3, '02': 1.6, '03': 1.6, '04': 2.2, '05': .9, '06': 2.0, '07': 1.4, '08': 1.3, '09': .5, '10': 1.1, '11': .5, '12a': 1.5, '12b': 1.3, '13': 2.2, '14': .7, '15': .8, '16': .4, '17': 1.1, '18': 1.1}
L = lambda k: J[k]['len'] if k in J else EST[k]
C, N, t = {}, {}, 0.0
def shot(n, d, **ln):
    """ln: line = seconds after the cut"""
    global t
    C[n] = round(t, 3); [N.__setitem__(k[1:], round(t + v, 3)) for k, v in ln.items()]; t += d
shot('s0', .26 + L('01') + .0, l01=.26)
shot('s1', .80 + L('02') + .12, l02=.80)
shot('s2', .80 + L('03') + .06, l03=.80)
shot('s3', .18 + L('04') + .10, l04=.18)
shot('s4', .80 + L('05') + .14, l05=.80)
shot('s5', .80)
shot('s6', 3.90)
shot('s7', 1.50)
shot('s8', .95)
shot('s9', .08 + L('06') + .10 + L('07') + .92, l06=.08, l07=.08 + L('06') + .10)
shot('s10', .22 + L('08') + .14, l08=.22)
shot('s11', .84 + L('09') + .10, l09=.84)
shot('s12', .28 + L('10') + .12 + L('11') + .06, l10=.28, l11=.28 + L('10') + .12)
shot('s13', 1.50)
shot('s14', 1.20)
shot('s15', 1.35)
shot('s16', .06 + L('12a') + .02, l12a=.06)
shot('s17', .02 + L('12b') + .06, l12b=.02)
shot('s18', 2.25, l17=.62)
shot('s19', .08 + L('18') + .52, l18=.08)
a = .30; b = a + L('13') + .14; c = b + L('14') + .10; e = c + L('15') + .22
shot('s20', e + L('16') + .62, l13=a, l14=b, l15=c, l16=e)
k = list(C); json.dump(dict(cuts=C, lines=N, end=round(t, 3), dur={n: round((C[k[i + 1]] if i + 1 < len(k) else t) - C[n], 3) for i, n in enumerate(k)}), open(P + '/build/timeline.json', 'w'), indent=0)
k = list(C); print('end', round(t, 2), 'pictures', round(t * 24)); print([(n, C[n], round((C[k[i + 1]] if i + 1 < len(k) else t) - C[n], 2)) for i, n in enumerate(k)])
