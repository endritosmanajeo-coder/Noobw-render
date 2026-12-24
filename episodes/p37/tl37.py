# tl37.py: the real clock of the long film. Cuts the narrator takes into phrases, sets them one after the other, and every picture change and event hangs on a word.
#   python3 tl37.py  -> v/final_*.wav (48 kHz stereo), build/voices.json, build/timeline.json, build/script.json
import sys, json, re, os; sys.path.insert(0, '/home/claude/bl')
import numpy as np, soundfile as sf, soxr; from difflib import SequenceMatcher
P = '/home/claude/p37'; V = P + '/v'; B = P + '/build'; SR = 48000; J = json.load(open(B + '/takes.json')); _a = sys.argv[1:]
PICK = json.load(open(B + '/pick.json')) if os.path.exists(B + '/pick.json') else {}; TEMPO = float(os.environ.get('TEMPO', 1.0))
# phrase name -> (line, text)
PH = [('a1', 'p01', "In this town, black ropes hang from the clouds."), ('a2', 'p01', "And you never, EVER pull one."),
      ('b1', 'p02', "Nobody knows what's at the top."), ('b2', 'p02', "Our neighbor wanted to find out."), ('b3', 'p02', "We still have his shoes."),
      ('c1', 'p03', "So we walk around them. And we never look up."), ('c2', 'p03', "Because every night, something walks up there."), ('c3', 'p03', "And every morning, another town is gone."),
      ('d1', 'p04', "This is my little sister, Lulu."), ('d2', 'p04', "She walks into everything."), ('d3', 'p04', "There's only one way to stop her."), ('d4', 'p04', "Mom says it's the hair."),
      ('e1', 'p05', "But the footprints came closer."), ('e2', 'p05', "Dad measured one."), ('e3', 'p05', "Then he measured our town."),
      ('f1', 'p06', "So I followed them."), ('f2', 'p06', "And they were strange. They went in circles."), ('f3', 'p06', "They went into the lake."), ('f4', 'p06', "And then, straight into the mountain."), ('f5', 'p06', "Just like Lulu... and the fridge."), ('f6', 'p06', "It wasn't hunting us. It couldn't see us."),
      ('g1', 'p07', "That night, something covered the moon. It wasn't a cloud."), ('g2', 'p07', "It was a foot."), ('g3', 'p07', "But there's only one way to stop someone who can't see."), ('g4', 'p07', "So I did the one thing you never do."), ('g5', 'p07', "I pulled."),
      ('h1', 'p08', "The foot stopped."), ('h2', 'p08', "And then, the fingers came."), ('h3', 'p08', "Feeling. Searching. Until they found me."),
      ('j1', 'p09', "I couldn't scream."), ('j2', 'p09', "Because he looked exactly like Lulu."), ('j3', 'p09', "So I did what Mom does."),
      ('k1', 'p10', "And there they were. All the lost towns. Stuck in his hair, with the lights still on."), ('k2', 'p10', "Even our neighbor. He wanted his shoes back."),
      ('l1', 'p11', "So we gave him a clip. The only one that was big enough."), ('l2', 'p11', "Now the tram is always late. But the view is amazing."),
      ('m1', 'p12', "And every night, I pull one rope."), ('m2', 'p12', "Just to say good night.")]
norm = lambda w: re.sub(r"[^a-z']", '', w.lower())
def rms(x, sr, h=.005): n = int(sr * h); m = len(x) // n; return np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1) + 1e-12)
def phrases(line, take):
    """finds every phrase of a line in a take and cuts it out in the silence before and after it -> {name: (sound, words)}"""
    x, sr = sf.read(f'{V}/take_{line}_{take}.wav', dtype='float64'); x = x if x.ndim == 1 else x.mean(1); W = J[f'{line}_{take}']['words']; heard = [norm(w[0]) for w in W]; want = [(n, norm(q)) for n, l, t in PH if l == line for q in t.replace('...', ' ').split()]
    m = SequenceMatcher(None, [q for _, q in want], heard, autojunk=False); at = {}
    for a, b, k in m.get_matching_blocks():
        for i in range(k): at[a + i] = b + i
    out = {}; names = [n for n, l, t in PH if l == line]; e = rms(x, sr); e = 20 * np.log10(e / e.max()); off = J[f'{line}_{take}'].get('cut', 0.0); spans = []
    for n in names:
        idx = [i for i, (q, _) in enumerate(want) if q == n]; got = [at[i] for i in idx if i in at]; miss = [want[i][1] for i in idx if i not in at]
        if miss: print('   not heard in', line, take, n, miss, '| heard:', ' '.join(heard)[:160])
        last = len(W) - 1 if n == names[-1] else got[-1]; spans.append([W[got[0]][1] + off, W[last][2] + off, got[0], last])
    for i, n in enumerate(names):
        a, b, k0, k1 = spans[i]; lo = spans[i - 1][1] if i else 0.0; hi = spans[i + 1][0] if i + 1 < len(names) else len(x) / sr; seek = lambda t0, t1: (t0 + .005 * (int(np.argmin(np.convolve(e[int(t0 / .005):max(int(t0 / .005) + 1, int(t1 / .005))], np.ones(5) / 5, 'same'))))) if t1 - t0 > .02 else (t0 + t1) / 2
        c0 = 0.0 if i == 0 else cut_; c1 = len(x) / sr if i + 1 == len(names) else seek(max(b - .12, a), max(hi + .10, b)); cut_ = c1; s = x[int(c0 * sr):int(c1 * sr)]; el = rms(s, sr); on = np.where(20 * np.log10(el / rms(x, sr).max()) > -38)[0]; i0, i1 = max(0, on[0] * .005 - .02), min(len(s) / sr, on[-1] * .005 + .07); s = s[int(i0 * sr):int(i1 * sr)]; base = c0 + i0
        ws = [dict(word=W[k][0], start=round(float(np.clip(W[k][1] + off - base, 0, len(s) / sr)), 3), end=round(float(np.clip(W[k][2] + off - base, .02, len(s) / sr)), 3)) for k in range(k0, k1 + 1)]; out[n] = (s, ws, sr)
    return out
def build():
    sys.argv = ['x']; import soundkit as S, voices as VO; VO.S = S; old = json.load(open(B + '/voices.json'))['lines']; O = json.load(open(B + '/voices_old.json'))['lines'] if os.path.exists(B + '/voices_old.json') else old; OUT = {}; TE = dict(p01=1.14, p02=1.16, p03=1.17, p04=1.21, p05=1.19, p06=1.21, p07=1.19, p08=1.12, p09=1.15, p10=1.20, p11=1.20, p12=1.14)
    def put(n, y, words, L_): y = y * (.70 / np.abs(y).max()); sf.write(f'{V}/final_{n}.wav', y.astype(np.float32), SR, subtype='PCM_24'); OUT[n] = dict(len=round(float(L_), 3), words=words)
    for l in sorted({l for _, l, _ in PH}):
        k = PICK.get(l, 21 if l != 'p03' else 2)
        for n, (x, ws, sr) in phrases(l, k).items():
            q = TE[l]; y = soxr.resample(x, sr, SR); y = S.rb(S.pk(y), q, 0, True) if abs(q - 1) > .005 else y; y = VO.small(S.fade(y, .004, .03), 110, 2.5); T = next(t for a, _, t in PH if a == n).replace('...', ' ').split(); w2 = [dict(word=w['word'], start=round(w['start'] / q, 3), end=round(w['end'] / q, 3)) for w in ws]
            if len(T) == len(w2): w2 = [dict(w, word=t) for w, t in zip(w2, T)]
            put(n, S.wet(y, 'street', .025), w2, len(x) / sr / q)
    tk = VO.tk; raw = lambda k: J[k]['words']; wl = lambda k, a=0.0, q=1.0: [dict(word=w[0], start=round(max(0, w[1] - a) / q, 3), end=round(max(.05, w[2] - a) / q, 3)) for w in raw(k)]
    y = VO.small(S.fade(tk('fits_1')[:int(.62 * SR)], .004, .08), 80, 3.0); put('fits', S.wet(y, 'street', .10), wl('fits_1'), .50)
    y = VO.small(S.fade(tk('luow_3')[:int(.62 * SR)], .004, .10), 170, 2.0); put('luow', S.wet(y, 'street', .02), wl('luow_3'), .42)
    y = VO.small(S.fade(tk('luhi_2')[:int(1.10 * SR)], .004, .08), 170, 1.5); put('luhi', S.wet(y, 'street', .02), wl('luhi_2'), .96)
    x = tk('ghi_3')[:int(1.70 * SR)]; y = VO.two_throats(VO.giant(S.fade(x, .004, .15), -5.5, -5.0, 1.0, .50, .36, 6.0)); y = S.wet(y, 'throat', .10); put('ghi', S.wet(y, 'sky', .14, 1.0, 4.0), wl('ghi_3'), 1.68)
    x = tk('gnight_2')[:int(.80 * SR)]; y = VO.two_throats(VO.giant(S.fade(x, .004, .10), -2.0, -3.5, .92, .55, .36, 6.5)); put('gnight', S.wet(S.filt(y, None, 5200, 1), 'sky', .45, .95, 4.0), wl('gnight_2', 0, .92), .76)
    y = VO.small(S.fade(tk('shoes_1')[:int(2.36 * SR)], .004, .10), 170, 2.0); put('shoes', S.wet(y, 'street', .10), wl('shoes_1'), 2.30)
    a, sr = sf.read(V + '/final_ow.wav', dtype='float64'); put('gow', S.rb(S.pk(a), 1.08, 1.5, False)[:int(3.0 * SR)], [dict(word='Ow.', start=.02, end=.70)], .72)
    for k in ('ow', 'who'): OUT[k] = O[k]
    json.dump(dict(sr=SR, lines=OUT), open(B + '/voices.json', 'w'), indent=0); return OUT
def clock(W):
    L, C, E = {}, {}, {}; end = lambda k: L[k] + W[k]['len']; w = lambda k, i: L[k] + W[k]['words'][i]['start']; wi = lambda k, t: next(L[k] + q['start'] for q in W[k]['words'] if norm(q['word']).startswith(t)); say = lambda k, t: L.__setitem__(k, t); cut = lambda k, t: C.__setitem__(k, t)
    cut('a1', 0.0); say('a1', .06); say('a2', end('a1') + .20); cut('a2', L['a2'] - .10); say('b1', end('a2') + .34); cut('b1', L['b1'] - .12); say('b2', end('b1') + .26); cut('b2', L['b2'] - .10); E['yank'] = max(end('b2') + .34, C['b2'] + 1.75); cut('b3', E['yank'] + 1.30); say('b3', C['b3'] + .20)
    say('c1', end('b3') + .52); cut('c1', L['c1'] - .14); say('c2', end('c1') + .30); cut('c2', L['c2'] - .12); E['steps'] = [C['c2'] + .72, C['c2'] + 2.12]; say('c3', max(end('c2') + .34, E['steps'][1] + 1.0)); cut('c3', L['c3'] - .12)
    say('d1', end('c3') + .70); cut('d1', L['d1'] - .14); E['lulu'] = wi('d1', 'lulu'); say('d2', end('d1') + .30); cut('d2', L['d2'] - .08); E['bonk'] = [C['d2'] + .47, C['d2'] + 1.17, C['d2'] + 1.87]; cut('d3', E['bonk'][2] + .42); say('d3', C['d3'] + .08); E['tug'] = end('d3') + .24; say('luow', E['tug'] + .05); cut('d4', E['tug'] + 1.10); say('d4', C['d4'] + .06); E['click'] = end('d4') + .22; say('luhi', E['click'] + .16)
    cut('e1', end('luhi') + .40); say('e1', C['e1'] + .16); cut('e2', end('e1') + .22); say('e2', C['e2'] + .06); cut('e3', end('e2') + .22); say('e3', C['e3'] + .06); E['fits'] = end('e3') + .60; say('fits', E['fits']); cut('f1', end('fits') + .85)
    say('f1', C['f1'] + .10); cut('f2', end('f1') + .16); say('f2', C['f2'] + .06); cut('f3', end('f2') + .16); say('f3', C['f3'] + .06); cut('f4', end('f3') + .26); say('f4', C['f4'] + .06); cut('f5', end('f4') + .34); say('f5', C['f5'] + .10); E['fridge'] = end('f5') + .06; cut('f6', E['fridge'] + .62); say('f6', C['f6'] + .14); E['see'] = wi('f6', 'see'); cut('g1', end('f6') + .70)
    say('g1', C['g1'] + .30); cut('g2', end('g1') + .40); say('g2', C['g2'] + .14); cut('g3', end('g2') + .55); say('g3', C['g3'] + .10); cut('g4', end('g3') + .14); say('g4', C['g4'] + .06); cut('g5', end('g4') + .16); say('g5', C['g5'] + .70); E['pull'] = end('g5') + .34; E['ow'] = E['pull'] + .80; say('ow', E['ow']); cut('h1', end('ow') + .55)
    say('h1', C['h1'] + .30); cut('h2', end('h1') + .40); say('h2', C['h2'] + .10); t = end('h2') + .12; E['tok'] = [t, t + .65, t + 1.25]; cut('h3', E['tok'][2] + .55); say('h3', C['h3'] + .12); E['srch'] = wi('h3', 'search'); E['nose'] = end('h3') + .16; cut('h4', E['nose'] + .85); cut('i1', C['h4'] + 2.30); cut('i2', C['i1'] + 2.05); say('who', C['i2'] + .35); cut('j1', end('who') + .45)
    say('j1', C['j1'] + .10); cut('j2', end('j1') + .26); say('j2', C['j2'] + .06); E['lulu2'] = wi('j2', 'lulu'); cut('j3', end('j2') + .34); say('j3', C['j3'] + .06); E['part'] = wi('j3', 'mom') - .10; cut('j4', max(end('j3') + .30, E['part'] + 1.20)); E['open'] = C['j4'] + .45; cut('j5', E['open'] + 1.55); say('ghi', C['j5'] + .80); cut('k1', end('ghi') + .30)
    say('k1', C['k1'] + .36); cut('k2', end('k1') + .28); say('k2', C['k2'] + .08); say('shoes', end('k2') + .12); cut('l1', end('shoes') + .20); say('l1', C['l1'] + .14); E['clip'] = end('l1') + .20; cut('l2', E['clip'] + 1.25); say('l2', C['l2'] + .10); cut('m1', end('l2') + .45)
    say('m1', C['m1'] + .30); E['gpull'] = end('m1') + .28; say('gow', E['gpull'] + .50); say('m2', end('gow') + .32); say('gnight', end('m2') + .34); E['sleep'] = [round(L['gnight'] + 1.36 + .115 * i, 4) for i in range(11)]; E['tilt'] = L['gnight'] + 1.90; END = round((L['gnight'] + 3.45) * 24) / 24
    q = lambda v: [round(round(x * 24) / 24, 4) for x in v] if isinstance(v, list) else round(round(v * 24) / 24, 4); C = {k: q(v) for k, v in C.items()}; ks = list(C); D_ = {k: round((C[ks[i + 1]] if i + 1 < len(ks) else END) - C[k], 4) for i, k in enumerate(ks)}
    json.dump(dict(end=round(END, 4), dur=D_, cuts=C, events={k: ([round(x, 3) for x in v] if isinstance(v, list) else round(v, 3)) for k, v in E.items()}, lines={k: round(v, 3) for k, v in L.items()}), open(B + '/timeline.json', 'w'), indent=0); return dict(end=END, dur=D_, cuts=C, events=E, lines=L)
if __name__ == '__main__' and _a[:1] == ['build']:
    W = build(); T = clock(W); print('film', round(T['end'], 2), 's', round(T['end'] * 24), 'pictures'); print(' '.join(f"{k}:{T['cuts'][k]:.2f}+{T['dur'][k]:.2f}" for k in T['cuts'])); sys.exit()
if __name__ == '__main__' and _a[:1] == ['clock']:
    W = json.load(open(B + '/voices.json'))['lines']; T = clock(W); print('film', round(T['end'], 2), 's', round(T['end'] * 24), 'pictures'); print(' '.join(f"{k}:{T['cuts'][k]:.2f}+{T['dur'][k]:.2f}" for k in T['cuts'])); sys.exit()
if __name__ == '__main__':
    for l in sorted({l for _, l, _ in PH}):
        ks = [k.split('_')[1] for k in J if k.split('_')[0] == l and (not _a or k.split('_')[1] in _a)]
        for k in sorted(ks, key=int):
            q = phrases(l, k); print(l, k, 'f0', J[f'{l}_{k}']['f0_med'], ' '.join(f'{n}:{len(s) / sr:.2f}' for n, (s, w, sr) in q.items()), '| all', round(sum(len(s) / sr for s, w, sr in q.values()), 2))
