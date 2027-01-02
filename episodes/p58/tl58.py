# tl58.py : the timeline of SCARY STORIES UNDER THE BED
import json, os
P = '/home/claude/p58'; J = json.load(open(P + '/build/voices.json'))['lines']; L = lambda k: J[k]['len']; W = lambda k, i: J[k]['words'][i]['start']
C, N, t = {}, {}, 0.0
def shot(n, d, **ln):
    global t
    C[n] = round(t, 3); [N.__setitem__(k[1:], round(t + v, 3)) for k, v in ln.items()]; t += d
a = .60; half = W('01', 4) - .06                                                            # 'right above us' comes over the whole group
shot('s0', a + half, l01=a)
shot('s1', L('01') - half + .80)
shot('s2', .10 + L('02') + .10, l02=.10)
shot('s3', .10 + L('03') + .22, l03=.10)
shot('s4', .10 + L('04') + .28, l04=.10)
shot('s5', .16 + L('05') + .34, l05=.16)
shot('s6', .10 + L('06') + .08, l06=.10)
shot('s7', .06 + L('07') + .02 + L('08') + .10, l07=.06, l08=.08 + L('07'))
shot('s8', .14 + L('09') + .16, l09=.14)
shot('s9', .24 + L('10') + .42, l10=.24)
shot('s10', .60 + L('11') + .20, l11=.60)
shot('s11', .86 + L('12') + .26, l12=.86)
shot('s12', 1.35, l13=.0)
shot('s13', .22 + L('14') + .30, l14=.22)
shot('s14', .12 + L('15') + .20, l15=.12)
shot('s15', 1.00 + L('16') + .60, l16=1.00)
shot('s16', .42 + L('17') + .52, l17=.42)
shot('s17', 1.20 + L('18') + .28, l18=1.20)
k = list(C); json.dump(dict(cuts=C, lines=N, end=round(t, 3), dur={n: round((C[k[i + 1]] if i + 1 < len(k) else t) - C[n], 3) for i, n in enumerate(k)}), open(P + '/build/timeline.json', 'w'), indent=0)
print('end', round(t, 2), 'pictures', round(t * 24)); print([(n, C[n], round((C[k[i + 1]] if i + 1 < len(k) else t) - C[n], 2)) for i, n in enumerate(k)])
