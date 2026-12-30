# tl54.py : the time line of HE'S IN EVERY PHOTO OF ME
import json, os; P = '/home/claude/p54'; f = lambda x: round(round(x * 24) / 24, 4)
G = {'01': 2.0, '02': .7, '03': .7, '04': .9, '05': 1.5, '06': .45, '07': 1.0, '08': 1.0, '09': 1.5, '10': 1.5, '11': 1.7, '12': 1.6, '13': 1.5, '14': 2.3, '15': .9, '16': 1.5, '17': .5, '18': 1.8, '19': .9, '20': 1.9, '21': 1.0, '22': 1.0, '23': 1.3}
try: V = json.load(open(P + '/build/voices.json'))['lines']; n = lambda k: V[k]['words'][-1]['end'] if V[k].get('words') else V[k]['len']
except Exception: n = lambda k: G[k]
L, C = {}, {}
C['s0'] = 0; L['01'] = .10; C['s1'] = f(L['01'] + n('01') + .12); C['s2'] = f(C['s1'] + .75); L['02'] = round(C['s2'] + .34, 3); L['03'] = round(L['02'] + n('02') + .36, 3); L['04'] = round(L['03'] + n('03') + .32, 3); C['s3'] = f(L['04'] + n('04') + .04)
L['05'] = round(C['s3'] + .62, 3); C['s4'] = f(L['05'] + n('05') + .14); L['06'] = round(C['s4'] + 1.05, 3); C['s5'] = f(L['06'] + n('06') + .16); L['07'] = round(C['s5'] + .04, 3); L['08'] = round(C['s5'] + .16, 3); C['s6'] = f(C['s5'] + 1.25); L['09'] = round(C['s6'] + .10, 3); C['s6b'] = f(L['09'] + n('09') + .08)
C['s7'] = f(C['s6b'] + .84); L['10'] = round(C['s7'] + 1.85, 3); C['s8'] = f(L['10'] + n('10') + .08); C['s9'] = f(C['s8'] + 3.42); L['11'] = round(C['s9'] + .46, 3); L['12'] = round(L['11'] + n('11') - .12, 3); C['s10'] = f(L['12'] + n('12') + .05)
L['23'] = round(C['s10'] + .85, 3); C['s10b'] = f(L['23'] + n('23') - .10); L['13'] = round(C['s10b'] + .28, 3); C['s10c'] = f(L['13'] + n('13') + .92); C['s11'] = f(C['s10c'] + 1.75); L['14'] = round(C['s11'] + .35, 3); L['15'] = round(L['14'] + n('14') + .22, 3); C['s12'] = f(L['15'] + n('15') + .12); L['16'] = round(C['s12'] + .62, 3)
C['s13'] = f(L['16'] + n('16') + .34); L['22'] = round(C['s13'] + .66, 3); L['17'] = round(C['s13'] + 2.95, 3); C['s13b'] = f(C['s13'] + 5.0); C['s14'] = f(C['s13b'] + 1.75); C['s14b'] = f(C['s14'] + 1.4); C['s15'] = f(C['s14b'] + 1.5); L['18'] = round(C['s15'] + .12, 3); L['19'] = round(L['18'] + n('18') + .08, 3); C['s16'] = f(L['19'] + n('19') + .06)
L['20'] = round(C['s16'] + 1.10, 3); C['s16b'] = f(L['20'] + n('20') + .02); L['21'] = round(C['s16b'] + .06, 3); end = f(L['21'] + n('21') + .10)
k = list(C); D = {a: round((C[k[i + 1]] if i + 1 < len(k) else end) - C[a], 4) for i, a in enumerate(k)}; json.dump(dict(cuts=C, dur=D, lines=L, end=end), open(P + '/build/timeline.json', 'w'), indent=0); print('end', end, 'pictures', round(end * 24)); print(' '.join(f'{i}/{a}:{C[a]:.2f}+{D[a]:.2f}' for i, a in enumerate(C))); print(L)
