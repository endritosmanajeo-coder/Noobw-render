# sound34.py (p34, THE MONSTER'S MOM): every sound, the music and the mix in one file.   python3 sound34.py [check]
#   Real recordings: CC0 clips (FSD50K, build/real/src.json), finished effects of p29-p32, the real orchestra (VSCO 2 CE, CC0).
#   Music: all original.
import sys, os, json, math, importlib.util
sys.dont_write_bytecode = True; sys.path[:0] = ['/home/claude/p34', '/home/claude/bl']
import numpy as np, soundfile as sf, scipy.signal as ss, soxr
import foley29 as F
from foley29 import SR, T, pk, bp, lp, hp, put, modal, burst, grit, room, lay, thud, sweep_noise, smooth, BED
import orch
_sp = importlib.util.spec_from_file_location('mix32', '/home/claude/p32/mix.py'); MX = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(MX)
from numpy import pi
P = '/home/claude/p34'; B = P + '/build'; V = P + '/v'; db = MX.db
D = json.load(open(B + '/timeline.json')); C, DU, L = D['cuts'], D['dur'], D['lines']; W = json.load(open(B + '/voices.json'))['lines']; END = D['end']; N = int(round(END * SR))
wd = lambda k, n: L[k] + W[k]['words'][min(n, len(W[k]['words']) - 1)]['start']; le = lambda k: L[k] + W[k]['len']
RD = [B + '/real/'] + [f'/home/claude/{p}/build/real/' for p in ('p33', 'p32', 'p31', 'p30', 'p29')]
def rec(cid, *a, **k): F.REAL = next(d for d in RD if os.path.exists(d + cid + '.wav')); return F.rec(cid, *a, **k)
_IX = {p: json.load(open(f'/home/claude/{p}/build/fx/index.json')) for p in ('p32', 'p31', 'p30', 'p29')}
def old(name):
    p = next(q for q in _IX if name in _IX[q]); x = sf.read(f'/home/claude/{p}/build/fx/{name}.wav', dtype='float64')[0]; return x, _IX[p][name]['hit']
def st2(x): return np.stack([x, x], 1) if x.ndim == 1 else x
def rb(x, tempo=1.0, semis=0.0, formant=False):
    import subprocess; q = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f"apad=pad_dur=0.3,rubberband=tempo={tempo}:pitch={2 ** (semis / 12):.6f}:pitchq=quality:transients=smooth:window=short:formant={'preserved' if formant else 'shifted'}", '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True); return np.frombuffer(q.stdout, np.float32).astype(np.float64)[:int(len(x) / tempo)]
def env(x, pts): t = np.arange(len(x)) / SR; g = np.interp(t, *zip(*pts)); return x * (g if x.ndim == 1 else g[:, None])
HITS = np.zeros((N, 2)); LOG = []; os.makedirs(B + '/real', exist_ok=True)
def ev(t, x, lv, name='', pan=0.0, hit=None, stop=None):
    """a sound whose hit sits exactly on time t; lv = loudness on a phone speaker in dB; stop = cut it softly at this time"""
    if isinstance(x, str): name = name or x; x, hit = old(x) if hit is None else (old(x)[0], hit)
    x = st2(x) * db(lv - MX.loud(st2(x))); x = MX.panned(x, pan) if pan else x; h = hit or 0.0; t2 = max(0.0, t - h)
    if stop is not None: n = max(200, int((stop - t2) * SR)); x = x[:n].copy(); k = min(len(x), int(.05 * SR)); x[-k:] *= np.linspace(1, 0, k)[:, None]
    MX.add(HITS, x, t2); LOG.append((t, name, x, t2))

# ================================================================ the new sounds
r0 = np.random.default_rng(34)
def sniff(sp=.55): return room(grit(lay(.5, (rec('344692', .32, .62, sp, 120, 9000, fi=.01, fo=.05), 0, 1.), (pk(sweep_noise(.26, lambda u: 700 + 1500 * u, 1.2, r0, lambda u: np.sin(pi * u) ** .7)), 0, .7)), .4, 4), .12)
def wah(notes, inst='tbn_sus', seed=3):
    """grown-ups talking, heard by a bored child: a muted trombone that says wah wah wah. notes = [(t, midi, dur)]"""
    d = max(t + q for t, _, q in notes) + .3; S = orch.Score(d, seed=seed); [S.note(inst, t, m, q, .8, att=.012, rel=.05, human=.002) for t, m, q in notes]; y = soxr.resample(S.render(verb=.04, verb_secs=.5, comp=False), orch.SR, SR).mean(1); n = len(y); t = np.arange(n) / SR; o = np.zeros(n)
    for a, _, q in notes: u = (t - a) / q; o = np.maximum(o, np.where((u > 0) & (u < 1), np.sin(pi * np.clip(u, 0, 1)) ** .8, 0))
    lo = ss.sosfilt(ss.butter(2, (260 / (SR / 2), 620 / (SR / 2)), 'bandpass', output='sos'), y); hi = ss.sosfilt(ss.butter(2, (700 / (SR / 2), 1900 / (SR / 2)), 'bandpass', output='sos'), y); return room(np.tanh(2.2 * pk(lo * (1 - .7 * o) + 1.9 * hi * o)), .10, .4)
def ticks(d, rate0, rate1, seed=2):
    q = np.random.default_rng(seed); o = np.zeros(int(d * SR)); t = 0; i = 0
    while t < d - .05: y = pk(modal(burst(.8, q, 1500, 14000), [(2300 if i % 2 else 1850, .018, 1.), (4100, .012, .6), (900, .02, .5)], .05)); k = int(t * SR); m = min(len(y), len(o) - k); o[k:k + m] += y[:m]; t += 1 / (rate0 + (rate1 - rate0) * t / d); i += 1
    return room(o, .10)
def plopw(): return room(lay(.4, (thud(150, 160, .04, .2), 0, 1.), (pk(modal(burst(2, r0, 200, 5000), [(420, .05, 1.), (760, .04, .7), (1500, .03, .4)], .2)), 0, .7)), .12)
def pop(): return room(lay(.5, (rec('434143', .42, .75, 1.25, 150, fo=.1), 0, 1.), (pk(bp(r0.normal(0, 1, int(.25 * SR)), 2500, 11000, 1) * np.exp(-np.arange(int(.25 * SR)) / SR / .07)), .01, .5)), .2, .6)

def effects():
    s = lambda k, q: C[k] + q
    ev(.0, 'stomp_hero', -9, 'she is there', hit=0.0); ev(.02, 'creak_1', -19); ev(wd('01', 3) - .02, 'boom_far', -14, 'SON'); ev(s('s0', .50), 'eyes_wide', -23)
    for i, q in enumerate((.02, .15, .28)): ev(s('s1', q), f'step_{1 + i % 3}', -18, 'Dad runs')
    c = LN_('02'); ev(s('s1', .36), 'eyes_wide', -16); ev(s('s1', .38), 'gulp_quick', -21); ev(s('s1', 1.46), plopw(), -17, 'plunger falls', .3, 0); ev(c + .72, 'door_creak', -15, 'he closes the door'); ev(c + 1.02, 'mud_squish', -11, 'on her cheek'); ev(c + 1.02, 'settle', -14)
    a = 0
    for i in range(1, 5):
        t = i * pi / 12 - (C['s2'] % (pi / 12))
        if .02 < t < .46: a += 1; ev(s('s2', t), f'slipper_flap_{a}', -13.5, 'slipper', .5 - .2 * a)
    ev(wd('03', 2) - .01, 'mom_huff', -22); h = DU['s3'] / 2; ev(s('s3', .0), 'look_shing', -15, 'eyes', -.3); ev(s('s3', h), 'look_shing', -14, 'eyes', .3); ev(s('s3', .0), 'house_breath', -21, stop=C['s4'])
    ev(s('s4', .10), sniff(), -15, 'she sniffs', -.4, 0); ev(L['05'] + .02, 'ting', -17, 'the same mask'); ev(s('s5', .02), pop(), -12, 'confetti', 0, 0); ev(s('s5', .28), 'high_five', -17); ev(s('s5', .02), 'gasp_noob', -20)
    ev(s('s6', .15), 'blanket_whoosh_1', -20, 'photo'); ev(s('s6', .05), 'cloth_rustle_1', -23); ev(s('s6b', .0), 'text_flip', -14, 'click'); ev(s('s6c', .02), 'point_1', -20); ev(s('s7', .0), 'kids', -15, 'he laughs', -.2, stop=C['s7b'] + .02); ev(s('s7', .32), 'blanket_whoosh_2', -19, 'another photo', .4); ev(s('s7b', .0), 'text_flip', -14, 'click'); ev(s('s7b', .46), 'crash_zoom', -18)
    ev(s('s8', .0), ticks(DU['s8'], 6, 22), -20, 'the clock runs', hit=0); ev(s('s8', .02), 'cloth_rustle_1', -24)
    nb = [(q * .19 + r0.uniform(0, .04), 46 + int(r0.integers(0, 6)), .14 + .06 * r0.random()) for q in range(15)]; nm = [(q * .21 + .08 + r0.uniform(0, .04), 62 + int(r0.integers(0, 7)), .13 + .06 * r0.random()) for q in range(14)]; e = L['11'] - .05
    ev(s('s8', .05), wah(nb), -18.5, 'she talks', -.35, 0, stop=e); ev(s('s8', .05), wah(nm, 'tpt_sus', 5), -19.5, 'Mom talks', .3, 0, stop=e)
    c = C['s9']; t12 = L['12']; ev(c + .06, 'blanket_whoosh_2', -17, 'her head leaves'); ev(c + .34, 'door_creak', -19, stop=c + .62); ev(c + .62, 'door_slam', -10, 'door shut'); ev(c + .66, 'kids', -14, 'freedom', stop=t12 - .02); ev(c + .72, 'high_five', -18); ev(t12 - .06, 'closet_slam', -8, 'she is back'); ev(t12 - .03, 'stomp_hero', -12); ev(t12 + .02, 'gasp_noob', -18)
LN_ = lambda k: L[k]

# ================================================================ music
MUS = np.zeros((N, 2))
class Cue:
    def __init__(s, a, b, verb=.28, secs=1.8, ring=0.0, fade=.035, comp=True): s.a, s.b, s.verb, s.secs, s.ring, s.fade, s.comp = a, b, verb, secs, ring, fade, comp; s.d = max(.3, b - a) + ring + .4; s.S = orch.Score(s.d, seed=int(a * 100) + 3); s.x = np.zeros((int(s.d * SR), 2)); s.used = False
    def n(s, inst, t, m, dur, vel, **kw): s.used = True; kw.setdefault('human', .003); s.S.note(inst, max(0, t - s.a), m, dur, vel, **kw)
    def put(s, y, t, g=1.0):
        y = st2(y) * (.71 if y.ndim == 1 else 1); i = int((t - s.a) * SR); y, i = (y[-i:], 0) if i < 0 else (y, i); m = min(len(y), len(s.x) - i)
        if m > 0: s.x[i:i + m] += y[:m] * g
    def hit(s, name, t, g, **k): s.put(soxr.resample(orch.hit(name, **k), orch.SR, SR), t, g)
    def expr(s, inst, pts): s.S.expr(inst, [(t - s.a, v) for t, v in pts])
    def done(s, level, bright=1.0):
        y = s.x.copy()
        if s.used: q = soxr.resample(s.S.render(verb=s.verb, verb_secs=s.secs, bright=bright, comp=s.comp), orch.SR, SR); m = min(len(q), len(y)); y[:m] += q[:m]
        n = min(len(y), int((s.b - s.a + s.ring) * SR)); y = y[:n]; f = min(n, int((s.fade if not s.ring else s.ring) * SR)); y[-f:] *= np.cos(np.linspace(0, pi / 2, f))[:, None] ** 2; h = int(.1 * SR); p = np.convolve((y ** 2).mean(1), np.ones(h) / h, 'same') if n > h else (y ** 2).mean(1); y *= db(level) / (np.sqrt(p.max()) + 1e-9); MX.add(MUS, y, s.a)
def sting(c, t, dur, v, notes=(38, 39, 51, 56)):
    for m in notes: c.n('tbn_sus' if 46 <= m <= 65 else 'tuba_sus' if m < 46 else 'hrn_sus', t, m, dur, v, att=.004, rel=.10)
    for m in notes[:2]: c.n('cb_sus', t, m, dur, v, att=.006, rel=.1, legato=True); c.n('vc_sus', t, m + 12, dur, v, att=.006, rel=.1, legato=True); c.n('piano', t, m, dur + .1, v)
    c.hit('timp', t, .5 * v, midi=38)
def stroke(c, t, k, v, dur=.17):
    lo = (38, 39, 38, 44)[k % 4]                                           # Mom's own notes: D, Eb, D, G#
    for inst, m, w in (('cb_sus', lo - 12, 1.), ('vc_sus', lo, 1.), ('vc_sus', lo + 7, .7), ('vla_sus', lo + 12, .85), ('vln_sus', lo + 24, .5)): c.n(inst, t, m, dur, min(1, v * w), att=.007, rel=.11, legato=True)
    c.n('piano', t, lo - 12, dur + .12, v * .9, rel=.15); c.n('bsn_stac', t, lo, dur, v)
def braam(c, t, dur, v, low=38):
    for i, m in (('tuba_sus', low), ('tbn_sus', low + 12), ('tbn_sus', low + 13), ('hrn_sus', low + 18), ('cb_sus', low - 12), ('vc_sus', low), ('vc_sus', low + 1)): c.n(i, t, m, dur, v, att=.006, rel=.12)
    c.n('piano', t, low - 12, dur + .2, v); c.hit('timp', t, .6 * v, midi=low); c.hit('bass', t, .5 * v)
def whistle(notes, vib=5.5):
    """somebody whistles in the desert: notes = [(t, midi, dur)]"""
    d = max(t + q for t, _, q in notes) + .2; n = int(d * SR); f = np.zeros(n); g = np.zeros(n); t = np.arange(n) / SR
    for a, m, q in notes: i, j = int(a * SR), int((a + q) * SR); u = t[i:j] - a; f[i:j] = 440 * 2 ** ((m - 69) / 12) * (1 + .012 * np.sin(2 * pi * vib * u) * np.clip(u / .15, 0, 1) - .05 * np.exp(-u / .02)); g[i:j] = np.minimum(1, u / .02) * np.minimum(1, (q - u) / .03)
    y = np.sin(2 * pi * np.cumsum(f) / SR) * g + .10 * bp(np.random.default_rng(2).normal(0, 1, n), 1200, 5000, 1) * g; return room(y, .45, 1.6)
def music():
    s = lambda k, q: C[k] + q
    c = Cue(0, C['s1'] + .02, .30, 1.8); braam(c, .0, .55, 1.0)                                                      # she is there
    for m in (50, 51, 57): c.n('vc_trem', .5, m, 1.9, .5)
    for m in (74, 75): c.n('vln_trem', .5, m, 1.9, .4)
    braam(c, wd('01', 3), .35, .8, 36); c.done(-14.5)
    c = Cue(C['s1'], L['02'] + 1.02, .22, 1.3, fade=.012)                                                            # Dad, the hero, for a third of a second
    for i, (m, d) in enumerate(((62, .1), (66, .1), (69, .12))): c.n('tpt_stac', s('s1', .02 + .11 * i), m + 12, d, .95); c.n('hrn_stac', s('s1', .02 + .11 * i), m - 7, d, .8)
    for i, m in enumerate((56, 53, 51, 50, 56, 53, 51, 50)): c.n('bsn_stac', s('s1', .50 + .15 * i), m, .1, .7); c.n('vln_pizz', s('s1', .50 + .15 * i), m + 12, .1, .6)
    c.done(-16)
    c = Cue(C['s2'], C['s3'], .22, 1.3); a = 0                                                                       # Mom's notes under her slippers
    for i in range(1, 5):
        t = i * pi / 12 - (C['s2'] % (pi / 12))
        if .02 < t < .46: stroke(c, C['s2'] + t, a, .8); a += 1
    stroke(c, wd('03', 2), 0, .85); stroke(c, wd('03', 3), 3, 1.0, .3); c.done(-15.5)
    h = DU['s3'] / 2; c = Cue(C['s3'], C['s4'] + .3, .40, 2.4, ring=.3)                                              # high noon in the living room (our own tune)
    c.put(whistle([(.02, 81, .15), (.18, 84, .13), (.32, 83, .26), (h + .02, 76, .15), (h + .18, 79, .13), (h + .32, 77, .34)]), C['s3'], .5)
    for t in (0, h): [c.n('harp', C['s3'] + t, m, .6, .8) for m in (45, 52, 57)]; c.hit('timp', C['s3'] + t, .35, midi=40)
    for i in range(8): c.n('vln_pizz', C['s3'] + i * h / 4, 57 if i % 4 else 64, .08, .5)
    c.done(-17)
    c = Cue(C['s4'], C['s5'], .28, 1.8); z = L['05']                                                                 # suspense that turns into honey
    for m in (52, 53): c.n('vc_trem', C['s4'], m, z - C['s4'], .5)
    for i in range(int((z - C['s4']) / .30)): c.n('bsn_stac', s('s4', .15 + .30 * i), (45, 46)[i % 2], .1, .5)
    [c.n('harp', z - .02 + .035 * i, m, .8, .6) for i, m in enumerate((55, 59, 62, 67, 71, 74, 79, 83, 86))]; [c.n('vln_sus', z + .05, m, .8, .55, legato=True, att=.1) for m in (67, 71, 74)]; [c.n('glock', z + .30 + .08 * i, m, .4, .5) for i, m in enumerate((91, 95, 98))]; c.done(-18)
    c = Cue(C['s5'], C['s6'] + .05, .28, 1.7); t = C['s5']; c.hit('crash', t, .5)                                    # best friends
    for i, ms in enumerate(((67, 71, 74), (69, 72, 76), (71, 74, 79), (74, 79, 83))): [c.n('tpt_stac', t + .14 * i, m, .12, .95) for m in ms if m <= 84]; [c.n('vln_sus', t + .14 * i, m + 12, .13 if i < 3 else .55, .8, att=.01) for m in ms]; c.n('tuba_sus', t + .14 * i, (43, 45, 47, 43)[i], .12, .9, att=.004); [c.n('glock', t + .14 * i, m + 12, .3, .7) for m in ms[-1:]]
    c.hit('timp', t + .42, .5, midi=43); c.done(-13)
    q = .235; lul = ((0, 79), (1, 83), (2, 81), (3, 79), (4, 76), (5, 78), (6, 79), (7, 83), (8, 86), (9, 84), (10, 83), (11, 81))                  # a lullaby for baby pictures (3/4), cut off by every scream
    for a, b in ((C['s6'], C['s6c']), (C['s7'], C['s7b'] + .44)):
        c = Cue(a, b, .30, 2.0, fade=.012); n_ = int((b - a) / q) + 1
        for u, m in lul[:n_]: c.n('glock', a + .03 + u * q, m + 12, .4, .55); c.n('harp', a + .03 + u * q, m, .4, .5); (c.n('vc_sus', a + .03 + u * q, (43, 48, 43, 50)[(u // 3) % 4], q * 2.8, .5, legato=True, att=.08) if u % 3 == 0 else [c.n('vln_pizz', a + .03 + u * q, x, .1, .4) for x in (62, 67)])
        c.done(-18.5)
    for k in ('s6c', 's7b'): t = C[k] + (.44 if k == 's7b' else 0); c = Cue(t, t + .55, .25, 1.4, ring=.2); sting(c, t + .02, .30, .9, (38, 39, 51, 56, 63)); c.done(-15)
    c = Cue(C['s8'], L['11'], .22, 1.4, fade=.02); q = .21                                                           # waiting-room music (our own)
    for i in range(16):
        t = s('s8', .03 + q * i)
        if t > L['11'] - .05: break
        c.n('vln_pizz', t, (43, 50, 47, 50, 48, 55, 50, 54)[i % 8] + 12, .1, .6); [c.n('vln_pizz', t + q / 2, m, .08, .35) for m in ((67, 71), (66, 69))[(i // 4) % 2]]
        if i % 2 == 0: c.n('glock', t, (91, 88, 86, 83, 88, 86, 84, 81)[(i // 2) % 8], .3, .4); c.n('cl_stac', t, (67, 64, 62, 59, 64, 62, 60, 57)[(i // 2) % 8], .1, .5)
    c.done(-21); c = Cue(L['11'], C['s9'] + .02, .25, 1.4); [c.n('hrn_stac', L['11'] + .02, m, .12, .8) for m in (55, 59)]; [c.n('tpt_stac', wd('11', 1), m, .16, .9) for m in (67, 71, 74)]; c.n('tuba_sus', wd('11', 1), 43, .2, .9, att=.004); c.done(-17)
    a = C['s9'] + .56; b = L['12'] - .08; c = Cue(a, b, .25, 1.5, fade=.01)                                          # freedom, for half a second
    for i, m in enumerate((74, 78, 81, 86)): c.n('tpt_stac', a + .10 * i, m - 12 if m > 84 else m, .09, 1.0); c.n('glock', a + .10 * i, m + 12, .3, .7); c.n('vln_sus', a + .10 * i, m, .10, .8, att=.008); c.n('timp', a, 50, .1, .1) if False else None
    c.hit('snare', a, .2); c.hit('crash', a + .30, .4); c.done(-14)
    t = L['12'] - .06; c = Cue(t, END, .30, 1.8, fade=.01); braam(c, t + .02, .45, 1.0); no = L['13']
    for m in (50, 51, 57): c.n('vc_trem', t + .5, m, END - t - .5, .55)
    for m in (74, 75, 80): c.n('vln_trem', no, m, END - no, .6)
    c.done(-14.5)

# ================================================================ mix
SPEECH = {'01': -9.0, '02': -11.0, '03': -10.0, '04': -10.0, '05': -11.0, '06': -9.0, '07': -10.0, '08': -8.5, '09': -8.5, '10': -11.0, '11': -9.0, '12': -9.0, '13': -9.0}; DUCK = {'01': -5, '02': -4, '03': -4, '04': -4, '05': -3, '06': -3, '07': -4, '08': -4, '09': -4, '10': -6, '11': -4, '12': -5, '13': -3}
def bed():
    def loop(f, g, lo, hi, sp=1.0): x, sr = sf.read(next(d for d in RD if os.path.exists(d + f + '.wav')) + f + '.wav', dtype='float64'); x = x if x.ndim == 1 else x.mean(1); x = soxr.resample(x, sr * sp, SR); x = ss.sosfilt(ss.butter(2, (lo / (SR / 2), hi / (SR / 2)), 'bandpass', output='sos'), x); k = int(.8 * SR); w = np.linspace(0, 1, k); y = x[:-k].copy(); y[:k] = y[:k] * w + x[-k:] * (1 - w); y = np.tile(y, N // len(y) + 2); y = np.stack([y[:N], np.roll(y, 9377)[:N]], 1); return y * db(g) / (np.sqrt((y ** 2).mean()) + 1e-9)
    return loop('45642', -44, 120, 1200, .7)                                  # the quiet room at night
def main():
    effects(); music(); voice, mk = np.zeros((N, 2)), np.zeros(N)
    for k, t in L.items(): x = st2(sf.read(f'{V}/final_{k}.wav', dtype='float64')[0]); n = W[k]['len']; MX.add(voice, x, t, db(SPEECH[k] - MX.talk_level(x[:int(n * SR)]))); i, j = int(t * SR), min(N, int((t + n) * SR)); mk[i:j] = np.minimum(mk[i:j], DUCK[k])
    sm = lambda x, q: ss.sosfiltfilt(ss.butter(1, 1 / (2 * pi * q) / (SR / 2), output='sos'), np.concatenate([x[-SR:], x, x[:SR]]))[SR:-SR]; dm = sm(np.concatenate([mk[int(.05 * SR):], mk[:int(.05 * SR)]]), .03); quiet = [(L['02'] + 1.30, C['s2'] - .01)]; gate = MX.ramp_gate(N, quiet, fall=.05)
    low = ss.butter(1, 125 / (SR / 2), output='sos'); sfx = HITS * db(dm * .5)[:, None] + bed(); mus = MUS * db(dm)[:, None]; sfx, mus = (x * gate[:, None] for x in (sfx, mus)); sfx, mus = (x - .50 * ss.sosfiltfilt(low, x, axis=0) for x in (sfx, mus)); res = {}
    for name, y in (('mix', sfx + mus + voice), ('mix_nomusic', sfx + voice)): y, lu, tp = MX.master(y, -14.0); sf.write(f'{B}/{name}.wav', y, SR, subtype='PCM_24'); res[name] = y; print(f'{name}.wav {len(y) / SR:.3f} s {lu:.1f} LUFS true peak {tp:.2f} dB, {len(LOG)} sounds')
    pv, po, pm = MX.phone(voice), MX.phone(sfx + mus), MX.phone(sfx + mus + voice)
    for k, t in sorted(L.items(), key=lambda q: q[1]): i, j = int(t * SR), min(N, int(le(k) * SR)); m = 960; a = (pv[i:j][:(j - i) // m * m].reshape(-1, m) ** 2).mean(1); b = (po[i:j][:(j - i) // m * m].reshape(-1, m) ** 2).mean(1); on = a > a.max() * .03; q = 10 * np.log10(a[on].mean() / (b[on].mean() + 1e-12)); print(f'  line {k} {t:6.2f}-{le(k):5.2f}: voice {q:+.0f} dB over the rest on a phone' + ('' if q >= 7 else '   <-- LOOK'))
    for t, name, x, t2 in sorted(LOG, key=lambda q: q[0]):
        i, j = int(t2 * SR), min(N, int((t2 + .5) * SR)); px = MX.phone(np.concatenate([x, np.zeros((SR, 2))]))[:j - i]; m = 2400; e = np.convolve(px ** 2, np.ones(m) / m, 'same'); p = int(np.argmax(e)); rest = pm[i:j][:len(px)] - px * gate[i:j][:len(px)]; q = 10 * np.log10(e[p] / (np.convolve(rest ** 2, np.ones(m) / m, 'same')[p] + 1e-12))
        if q < -9 or 'all' in sys.argv: print(f'  sound {t:6.2f} {name:24s} {q:+4.0f} dB against the rest' + ('   (hidden)' if q < -9 else ''))
    y = res['mix'].mean(1); n = 24000; print('  loudness every half second:', ' '.join(f'{10 * np.log10((pm[i:i + n] ** 2).mean() + 1e-12):.0f}' for i in range(0, N - n, n))); z = np.concatenate([y[-4800:], y[:4800]]); d = np.abs(np.diff(z)); print(f'  loop point: step {d[4799]:.4f} (normal steps there {np.percentile(d[4300:5300], 95):.4f})')
if __name__ == '__main__': main()
