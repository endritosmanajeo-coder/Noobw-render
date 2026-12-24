# parts39.py: the four parts of SOMETHING WALKS ABOVE OUR TOWN. Which pieces of film 1 (seconds of the film) follow each other, and where every line and every event lands.
import json, os
P0 = '/home/claude/p37'; P = '/home/claude/p39'; FPS = 24; D = json.load(open(P0 + '/build/timeline.json')); V = json.load(open(P0 + '/build/voices.json'))['lines']; C, EV, L = D['cuts'], D['events'], D['lines']
EDL = {
 1: [(0.0, 3.125), (3.125, 5.833), (5.833, 7.667), (7.667, 10.833), (11.125, 13.167), (13.167, 16.875), (16.875, 20.042), (20.042, 23.667), (36.375, 37.75), (37.75, 41.0), (18.917, 20.042)],
 2: [(24.0, 26.0), (26.0, 28.292), (28.292, 31.417), (31.417, 34.458), (34.458, 36.375), (41.333, 42.708), (42.708, 45.125), (45.125, 46.333), (46.333, 48.625), (48.625, 51.292), (51.292, 54.208), (57.167, 58.292)],
 3: [(74.917, 75.667), (54.583, 58.958), (58.958, 60.5), (60.5, 63.625), (63.625, 65.958), (65.958, 69.958), (69.958, 71.583), (71.583, 76.125), (76.125, 80.542), (80.542, 82.833), (82.833, 84.875), (84.875, 87.458)],
 4: [(84.875, 88.542), (88.542, 90.042), (90.042, 93.042), (93.042, 95.125), (95.125, 97.125), (97.125, 99.875), (99.875, 105.833), (105.833, 111.0), (111.0, 115.833), (115.833, 119.583), (119.583, 129.5)]}
BLACK = {1: 0.0, 2: 0.0, 3: 1.0, 4: 0.0}                                             # seconds of black at the end
SKIP = {1: {10}, 2: {11}, 3: {0}, 4: set()}                                          # pieces that are only a flash: no words from them
K = list(C); FB = [round(C[k] * FPS) for k in K] + [round(D['end'] * FPS)]
def pieces(n):
    """[(first picture, last picture + 1 in the film, first picture in the part)]"""
    o, p = [], 0
    for a, b in EDL[n]: i, j = round(a * FPS), round(b * FPS); o.append((i, j, p)); p += j - i
    return o, p + round(BLACK[n] * FPS)
def shot(i): k = next(q for q in range(len(K)) if FB[q] <= i < FB[q + 1]); return K[k], i - FB[k]
def there(n, t, words=True):
    """a moment of the film -> the moment in part n (None if it is not in it)"""
    for q, (i, j, p) in enumerate(pieces(n)[0]):
        if i / FPS - 1e-6 <= t < j / FPS and not (words and q in SKIP[n]): return t - i / FPS + p / FPS
def part(n):
    pc, nf = pieces(n); ln, vo = {}, {}
    for k, t in L.items():
        ws = [w for w in V[k]['words'] if there(n, t + w['start'] + .01) is not None]
        if not ws or (len(ws) < len(V[k]['words']) and k != 'who'): continue
        ln[k] = there(n, t + ws[0]['start'] + .01) - .01 - ws[0]['start']; vo[k] = dict(V[k], words=ws, len=min(V[k]['len'], ws[-1]['end'] + .12) if len(ws) < len(V[k]['words']) else V[k]['len'])
    ev = {}
    for k, v in EV.items(): ev[k] = [there(n, x) for x in v if there(n, x) is not None] if isinstance(v, list) else there(n, v)
    cu = {}
    for q, (i, j, p) in enumerate(pc): s = shot(i)[0]; cu[s if s not in cu else f'{s}_{q}'] = p / FPS
    ks = list(cu); return dict(cuts=cu, dur={k: (cu[ks[q + 1]] if q + 1 < len(ks) else nf / FPS) - cu[k] for q, k in enumerate(ks)}, events={k: v for k, v in ev.items() if v not in (None, [])}, lines=ln, end=nf / FPS), dict(lines=vo)
if __name__ == '__main__':
    for n in EDL:
        t, v = part(n); os.makedirs(f'{P}/{n}/build', exist_ok=True); json.dump(t, open(f'{P}/{n}/build/timeline.json', 'w')); json.dump(v, open(f'{P}/{n}/build/voices.json', 'w')); print('PART', n, round(t['end'], 2), 's', {k: round(x, 2) for k, x in t['cuts'].items()}); print('   ', {k: round(x, 2) for k, x in t['lines'].items()}); print('   ', {k: x if isinstance(x, list) else round(x, 2) for k, x in t['events'].items()}); print('    missing', [k for k in L if k not in t['lines'] and there(n, L[k] + .2) is not None])
