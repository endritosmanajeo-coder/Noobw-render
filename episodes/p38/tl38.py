# tl38.py (p38): listens to the takes, cuts them into phrases, sets the clock: every picture change hangs on a word.
#   python3 tl38.py listen | table | build | clock        -> v/final_*.wav, build/voices.json, build/timeline.json
import sys, json, re, os, glob; sys.path.insert(0, '/home/claude/bl'); sys.path.insert(0, '/home/claude/p38'); import numpy as np, soundfile as sf, soxr; from difflib import SequenceMatcher
P = '/home/claude/p38'; V = P + '/v'; B = P + '/build'; SR = 48000; _a = sys.argv[1:]; sys.argv = ['x']; import say as SY
J = json.load(open(B + '/takes.json')) if os.path.exists(B + '/takes.json') else {}; PICK = json.load(open(B + '/pick.json')) if os.path.exists(B + '/pick.json') else {}
for _k, _q in J.items():                                                            # 'is...difficult.' heard as one word -> two words
    W_ = []
    for w in _q['words']:
        m_ = re.match(r"^([A-Za-z']+)\.\.\.([A-Za-z'].*)$", w[0])
        if m_: W_ += [[m_.group(1), w[1], min(w[2], w[1] + .24), w[3]], [m_.group(2), max(w[1] + .26, w[2] - .56), w[2], w[3]]]
        else: W_.append(w)
    _q['words'] = W_
PH = [('a1', 'p01', "In this town, nobody takes off their shoes."), ('a2', 'p01', "I just did."), ('b1', 'p02', "We all wear iron boots."), ('b2', 'p02', "We dance in them."), ('b3', 'p02', "We sleep in them."), ('b4', 'p02', "Swimming is... difficult."),
      ('c1', 'p03', "Because if you take them off, you fall UP."), ('c2', 'p03', "Our neighbor took his off."), ('c2b', 'p03', "We still have them."), ('c3', 'p04', "And Mom has one tiny shoe on the shelf. She never says why."), ('d1', 'p05', "And up there, THEY are waiting."), ('d2', 'p05', "They stare at us all day. And they always look SO angry."),
      ('e1', 'p06', "Every year, on my birthday, they send a balloon with a box."), ('e2', 'p06', "There's an M on every box. Dad says it means MONSTER."), ('e3', 'p07', "So he locks them away. Nine birthdays. Nine boxes."), ('f1', 'p07', "But this year, I took the key."), ('f2', 'p08', "There was no monster. Just shoes."), ('f3', 'p08', "Baby shoes. Small shoes. Bigger shoes."), ('f4', 'p08', "And the last pair... was exactly my size."),
      ('g1', 'p09', "So I took off my boots. Just for one second."), ('h1', 'p10', "Dad kicked off his boots and jumped after me. But he fell back down."), ('h2', 'p10', "Mom jumped. She fell back down."), ('h3', 'p10', "EVERYBODY jumped. And everybody fell back down."), ('h4', 'p11', "And then I saw their boots. They were cardboard."), ('h5', 'p11', "They never needed them."), ('h6', 'p11', "They wore them... for me."),
      ('i1', 'p12', "And I kept falling. Until the sky turned around."), ('i2', 'p13', "They weren't angry. We just always saw them upside down."), ('i3', 'p13', "And the M... was never an M."), ('j1', 'p14', "Then a woman came running."), ('j2', 'p14', "And in her hand was... the other shoe."), ('k1', 'p15', "I was a baby. I held onto a balloon."), ('k2', 'p15', "She ran as fast as she could. But all she caught... was one shoe."), ('k3', 'p16', "So every birthday, she sent me new ones."), ('k3b', 'p16', "Just in case."),
      ('l1', 'p17', "Now I have two towns. Two families. And way too many shoes."), ('l2', 'p17', "And our neighbor? He was just on vacation."), ('m1', 'p18', "With my boots on, I fall home."), ('m2', 'p18', "And with my boots off... I fall home.")]
_s = open('/home/claude/p37/tl37.py').read(); exec(_s[_s.index("norm = lambda"):_s.index("def build():")])
def listen():
    sys.path.insert(0, '/home/claude/p37'); import voices as VO; from faster_whisper import WhisperModel; wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2)
    for f in sorted(glob.glob(V + '/take_*.wav')):
        k = os.path.basename(f)[5:-4]
        if k in J: continue
        x, sr = sf.read(f, dtype='float64'); m = VO.measure(x, sr); W = VO.words(wm, x, sr); J[k] = dict(text=SY.TX.get(k.split('_')[0], ''), heard=' '.join(w[0] for w in W), words=W, **m); print(k, m['len'], 'f0', m['f0_med'], m['f0_p90'], '|', J[k]['heard'][:200], '| low', [w[0] for w in W if w[3] < .5], flush=True)
    json.dump(J, open(B + '/takes.json', 'w'), indent=0)
TE = {**{f'p{i:02d}': 1.17 for i in range(1, 19)}, 'p01': 1.14, 'p05': 1.16, 'p08': 1.16, 'p11': 1.10, 'p13': 1.12, 'p14': 1.10, 'p15': 1.10, 'p16': 1.06, 'p18': 1.08}
XT = dict(aaa=(None, 2.6), uhoh=(None, .8), fit=(None, 1.1), what=(None, .7), no=(None, 1.8), got=(None, .9), woo=(None, 3.0))
def build():
    import soundkit as S; sys.path.insert(0, '/home/claude/p37'); import voices as VO; VO.S = S; OUT = {}
    def put(n, y, words, L_): y = y * (.70 / np.abs(y).max()); sf.write(f'{V}/final_{n}.wav', y.astype(np.float32), SR, subtype='PCM_24'); OUT[n] = dict(len=round(float(L_), 3), words=words)
    for l in sorted({l for _, l, _ in PH}):
        for n, (x, ws, sr) in phrases(l, str(PICK.get(l, 1))).items():
            q = TE[l]; y = soxr.resample(x, sr, SR); y = S.rb(S.pk(y), q, 0, True) if abs(q - 1) > .005 else y; y = VO.small(S.fade(y, .004, .03), 110, 2.5); T = next(t for a, _, t in PH if a == n).replace('...', ' ').split(); w2 = [dict(word=w['word'], start=round(w['start'] / q, 3), end=round(w['end'] / q, 3)) for w in ws]
            if len(T) == len(w2): w2 = [dict(w, word=t) for w, t in zip(w2, T)]
            else: print('words differ', n, len(T), len(w2), [w['word'] for w in w2])
            put(n, S.wet(y, 'street', .02), w2, len(x) / sr / q)
    for n, (k, mx) in XT.items():
        ks = [q for q in J if q.split('_')[0] == n]
        if not ks: OUT[n] = dict(len=mx * .8, words=[dict(word=dict(fit='Do they fit?', what='What?!').get(n, ''), start=0.0, end=mx * .7)]); continue
        k = PICK.get(n) or ks[0].split('_')[1]; x, sr = sf.read(f'{V}/take_{n}_{k}.wav', dtype='float64'); x = VO.trim(x, sr); y = VO.small(S.fade(soxr.resample(x, sr, SR)[:int(mx * SR)], .004, .08), 120, 2.0); ws = [dict(word=w[0], start=max(0, w[1]), end=w[2]) for w in J[f'{n}_{k}']['words']]; put(n, S.wet(y, 'street', .03 if n == 'fit' else .08), ws, min(mx, len(x) / sr))
    json.dump(dict(sr=SR, lines=OUT), open(B + '/voices.json', 'w'), indent=0); return OUT
def clock(W):
    L, C, E = {}, {}, {}; end = lambda k: L[k] + W[k]['len']; wi = lambda k, t: next(L[k] + q['start'] for q in W[k]['words'] if norm(q['word']).startswith(t)); say = lambda k, t: L.__setitem__(k, t); cut = lambda k, t: C.__setitem__(k, t)
    cut('a1', 0.0); say('aaa', 0.0); say('a1', .82); cut('a2', end('a1') + .10); say('a2', C['a2'] + .72)
    cut('b1', end('a2') + .42); say('b1', C['b1'] + .10); cut('b2', end('b1') + .12); say('b2', C['b2'] + .10); cut('b3', end('b2') + .28); say('b3', C['b3'] + .10); cut('b4', end('b3') + .34); say('b4', C['b4'] + .16); E['diff'] = wi('b4', 'diff')
    cut('c1', end('b4') + .72); say('c1', C['c1'] + .08); E['up'] = wi('c1', 'up'); cut('c2', end('c1') + .42); say('c2', C['c2'] + .10); say('c2b', end('c2') + .42); cut('c3', end('c2b') + .40); say('c3', C['c3'] + .12); E['why'] = wi('c3', 'she')
    cut('d1', end('c3') + .34); say('d1', C['d1'] + .16); cut('d2', end('d1') + .34); say('d2', C['d2'] + .95); E['scope'] = C['d2'] + .85; E['angry'] = wi('d2', 'angry')
    cut('e1', end('d2') + .40); say('e1', C['e1'] + .10); E['touch'] = wi('e1', 'balloon'); cut('e2', end('e1') + .30); say('e2', C['e2'] + .06); E['m'] = wi('e2', 'm'); E['monster'] = wi('e2', 'monster'); cut('e3', end('e2') + .50); say('e3', C['e3'] + .08); E['nine'] = wi('e3', 'nine'); E['shut'] = end('e3') + .05; E['lock'] = E['shut'] + .42
    cut('f1', E['lock'] + .42); say('f1', C['f1'] + .16); E['key'] = wi('f1', 'key'); cut('f2', end('f1') + .48); say('f2', C['f2'] + .34); E['pop'] = wi('f2', 'just') - .30; cut('f3', end('f2') + .30); say('f3', C['f3'] + .10); E['sh'] = [wi('f3', 'baby'), wi('f3', 'small'), wi('f3', 'bigger')]; cut('f4', end('f3') + .30); say('f4', C['f4'] + .12)
    cut('g1', end('f4') + .55); say('g1', C['g1'] + .10); E['clunk'] = [wi('g1', 'boots') + .10, wi('g1', 'just') + .30]; cut('g2', max(end('g1'), E['clunk'][1]) + .34); E['float'] = C['g2'] + .55; say('uhoh', C['g2'] + 1.55); E['whoosh'] = end('uhoh') + .16
    cut('h1', E['whoosh'] + .55); say('no', C['h1'] + .05); say('h1', C['h1'] + .30); E['djump'] = wi('h1', 'jumped') - .05; E['dback'] = wi('h1', 'but'); cut('h2', end('h1') + .34); say('h2', C['h2'] + .10); E['mjump'] = wi('h2', 'jumped') - .12; cut('h3', end('h2') + .36); say('h3', C['h3'] + .08); cut('h4', end('h3') + .46); say('h4', C['h4'] + .10); E['card'] = wi('h4', 'they'); cut('h5', end('h4') + .60); say('h5', C['h5'] + .24); cut('h6', end('h5') + .30); say('h6', C['h6'] + .34)
    cut('i1', end('h6') + 1.05); say('i1', C['i1'] + .16); E['turn'] = wi('i1', 'until') - .10; cut('i2', max(end('i1') + .45, E['turn'] + 2.1)); say('i2', C['i2'] + .22); E['roll'] = wi('i2', 'we') - .15; cut('i3', end('i2') + .50); say('i3', C['i3'] + .12); E['w'] = wi('i3', 'was'); cut('i4', end('i3') + .55); E['catch'] = C['i4'] + .52
    cut('j1', E['catch'] + 1.75); say('j1', C['j1'] + .34); cut('j2', end('j1') + .50); say('j2', C['j2'] + .14); E['shelf'] = end('j2') + .10; cut('k1', E['shelf'] + 1.40); say('k1', C['k1'] + .34); E['lift'] = wi('k1', 'balloon') + .15; cut('k2', end('k1') + .62); say('k2', C['k2'] + .10); E['grab'] = wi('k2', 'but') - .05; E['one'] = wi('k2', 'one'); cut('k3', end('k2') + .95); say('k3', C['k3'] + .16); say('k3b', end('k3') + .62); cut('k4', end('k3b') + .85); say('fit', C['k4'] + 1.55); E['hug'] = end('fit') + 1.05
    cut('l1', E['hug'] + 1.85); say('l1', C['l1'] + .20); cut('l2', end('l1') + .45); say('l2', C['l2'] + .10); say('what', end('l2') + .22); cut('m1', end('what') + .38); say('m1', C['m1'] + .10); E['on'] = C['m1'] + .55; E['drop'] = wi('m1', 'fall') - .12; cut('m2', end('m1') + 1.15); say('m2', C['m2'] + .30); E['off'] = wi('m2', 'boots') + .15; E['go'] = end('m2') + .42; END = round((E['go'] + .50) * 24) / 24
    q = lambda v: [round(round(x * 24) / 24, 4) for x in v] if isinstance(v, list) else round(round(v * 24) / 24, 4); C = {k: q(v) for k, v in C.items()}; ks = list(C); D_ = {k: round((C[ks[i + 1]] if i + 1 < len(ks) else END) - C[k], 4) for i, k in enumerate(ks)}
    json.dump(dict(end=round(END, 4), dur=D_, cuts=C, events={k: ([round(x, 3) for x in v] if isinstance(v, list) else round(v, 3)) for k, v in E.items()}, lines={k: round(v, 3) for k, v in L.items()}), open(B + '/timeline.json', 'w'), indent=0); return dict(end=END, dur=D_, cuts=C, events=E, lines=L)
if __name__ == '__main__':
    m = _a[0] if _a else 'clock'
    if m == 'listen': listen()
    if m == 'table':
        for l in sorted({l for _, l, _ in PH}):
            for k in sorted((k.split('_')[1] for k in J if k.split('_')[0] == l), key=int): q = phrases(l, k); print(l, k, 'f0', J[f'{l}_{k}']['f0_med'], ' '.join(f'{n}:{len(s) / sr:.2f}' for n, (s, w, sr) in q.items()), '| all', round(sum(len(s) / sr for s, w, sr in q.values()), 2))
    if m in ('build', 'clock'): W = build() if m == 'build' else json.load(open(B + '/voices.json'))['lines']; T = clock(W); print('film', round(T['end'], 2), 's', round(T['end'] * 24), 'pictures'); print(' '.join(f"{k}:{T['cuts'][k]:.2f}+{T['dur'][k]:.2f}" for k in T['cuts']))
