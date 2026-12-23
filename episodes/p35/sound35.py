# sound35.py (p35, THE SCENE AFTER THE CREDITS): every sound, the music and the mix in one file.   python3 sound34.py [check]
#   Real recordings: CC0 clips (FSD50K, build/real/src.json), finished effects of p29-p32, the real orchestra (VSCO 2 CE, CC0).
#   Music: all original.
import sys, os, json, math, importlib.util
sys.dont_write_bytecode = True; sys.path[:0] = ['/home/claude/p35', '/home/claude/bl']
import numpy as np, soundfile as sf, scipy.signal as ss, soxr
import foley29 as F
from foley29 import SR, T, pk, bp, lp, hp, put, modal, burst, grit, room, lay, thud, sweep_noise, smooth, BED
import orch
_sp = importlib.util.spec_from_file_location('mix32', '/home/claude/p32/mix.py'); MX = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(MX)
from numpy import pi
P = '/home/claude/p35'; B = P + '/build'; V = P + '/v'; db = MX.db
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
r0 = np.random.default_rng(35)
def crunch(a, b, sp=.62, cid='428938'): return room(grit(rec(cid, a, b, sp, 70, 9000, fi=.004, fo=.04), 4), .14, .5)
def snore(a, b, sp=.62): return room(rec('108517', a, b, sp, 45, 5000, fi=.05, fo=.08), .22, .8)
def broom(d=.34, seed=1): q = np.random.default_rng(seed); x = pk(sweep_noise(d, lambda u: 2600 + 1800 * np.sin(pi * u), 1.1, q, lambda u: np.sin(pi * u) ** 1.2)); return room(grit(x, 7), .14)
def popping(d, n, seed=2):
    q = np.random.default_rng(seed); o = np.zeros(int((d + .2) * SR))
    for t in np.sort(q.uniform(0, d, n)): y = pk(modal(burst(.7, q, 900, 9000), [(q.uniform(700, 1500), .015, 1.), (q.uniform(2200, 3800), .010, .6)], .06)) * q.uniform(.35, 1); k = int(t * SR); o[k:k + len(y)] += y[:len(o) - k]
    return room(o, .16)
def whoom(d=.9): return room(lay(d + .3, (pk(sweep_noise(d, lambda u: 180 + 1700 * u ** 2, 1.0, r0, lambda u: u ** 1.6 * (1 - u) ** .15)), 0, 1.)), .2)
def bonk(): return room(lay(.5, (pk(modal(burst(1.2, r0, 120, 2400), [(148, .07, 1.), (263, .05, .7), (540, .03, .45), (1150, .015, .3)], .3)), 0, 1.), (pk(modal(burst(1.0, r0, 200, 3000), [(171, .05, 1.), (318, .04, .6), (900, .015, .4)], .2)), .16, .45)), .18)
def click(): return room(pk(modal(burst(1.2, r0, 700, 6000), [(520, .03, 1.), (1300, .02, .7), (2700, .012, .4)], .12)), .25, .9)
def grow(d=.7): return room(grit(lay(d + .2, (pk(sweep_noise(d, lambda u: 900 + 1500 * u, 1.4, r0, lambda u: np.sin(pi * u) ** .8)), 0, .7)), .5, 5), .12)

def effects():
    s = lambda k, q: C[k] + q
    ev(s('s0', .10), 'eyes_wide', -15, 'his eyes open', hit=0); ev(s('s0', .02), 'house_breath', -19, stop=C['s1']); ev(s('s0', .70), crunch(.0, .55), -22, 'popcorn', -.1, 0); ev(s('s1', .0), 'point_1', -21); ev(s('s1', .62), 'eyes_slide_1', -19, 'he looks at the screen', .2); ev(s('s1', 1.05), crunch(.95, 1.5), -23, 'popcorn', -.1, 0)
    ev(s('s2', .30), 'house_sit', -10, 'two seats at once', .4); ev(s('s2', .32), 'creak_1', -16, 'poor seats', .4); ev(s('s2', .31), 'dad_land', -13); ev(s('s2', .40), popping(.5, 9), -21, 'popcorn jumps', 0, 0)
    for q, a in ((.95, 2.3), (1.55, 3.6), (2.95, 6.0)): ev(s('s3', q), crunch(a, a + .5, .48), -15 if q > 2 else -17, 'the giant eats', .4, 0)
    ev(s('s3', .10), 'eyes_slide_2', -21, '', .3); ev(s('s4', .0), 'text_flip', -20); ev(s('s4', .12), snore(3.1, 4.0), -13, 'he snores', .45, 0, stop=C['s5']); ev(s('s4', .05), 'teeth_noob', -21, 'his eyelids shake', -.2, stop=C['s5'])
    ev(s('s5', .02), grow(.6), -18, 'beards', 0, 0); ev(s('s5', .05), 'ting', -20); ev(s('s5', 1.05), whoom(1.6), -19, 'the camera flies back', 0, 0); ev(s('s5', 2.95), 'creak_2', -22, '', -.5)
    ev(s('s6', .46), click(), -12, 'black', 0, 0); ev(s('s6', .60), rec('400385', 4.55, 5.15, .8, 120, 7000), -17, 'everybody leans forward', -.4, 0); ev(s('s6', .68), 'creak_1', -18, '', .5); ev(s('s6', .74), 'gasp_noob', -21)
    ev(s('s7', .0), 'hero_whoosh', -15, 'she falls'); ev(s('s7', .26), rec('430977', .0, 2.2, .9, 30, 9000, fo=.5), -6, 'she lands', 0, 0); ev(s('s7', .26), 'stomp_hero', -8); ev(s('s7', .27), 'slipper_flap_1', -11, 'in slippers', .1); ev(s('s7', .60), 'cloth_rustle_1', -20); ev(s('s7', .78), 'eyes_snap', -15, 'her eyes')
    c = L['07'] + W['07']['words'][1]['start'] - .16; ev(c, 'crash_zoom', -14, 'right into our face'); ev(wd('07', 2) - .01, 'boom_far', -10, 'BEDTIME')
    a = C['s9']; ev(a + .02, 'blanket_fly', -12, 'wind', stop=C['s10']); ev(a + .03, popping(.8, 40, 5), -13, 'popcorn everywhere', 0, 0); ev(a + .04, rec('324895', .75, 1.75, .85, 90), -13, 'they all gasp', .3, 0); ev(a + .10, 'roar_monster', -15, 'everybody screams', -.4, stop=C['s10']); ev(a + .10, 'eyes_wide', -14); ev(a + 1.07, bonk(), -11, 'the bucket falls down', -.6, 0); ev(a + .02, 'hero_whoosh', -19, 'the bucket flies', -.4)
    ev(s('s10', .02), rec('430977', .0, 2.4, 1.0, 28, 8000, fo=.6), -8, 'MOM', 0, 0); ev(s('s10', .22), popping(.9, 16, 8), -23, 'popcorn falls', 0, 0)
    ev(s('s11', .0), broom(.44, 1), -10, 'broom', .2, 0); ev(s('s11', .95), broom(.30, 2), -17, 'broom', .3, 0)
    ev(L['08'] - .10, 'phew', -24); ev(s('s11', 2.62), 'deep_gulp', -26)
    for i, q in enumerate((.0, .10, .20)): ev(s('s12', q), f'step_{1 + i % 3}', -18, 'he comes back', -.6 + .3 * i)
    ev(s('s12', .46), 'pillow', -14, 'he sits', 0); ev(s('s12', .50), popping(.35, 6, 3), -22, '', 0, 0); ev(s('s12', 1.05), click(), -20, 'lights out', 0, 0); ev(s('s12', 1.55), 'neck_creak', -22, 'something rises behind him', .2); ev(s('s12', 1.6), 'house_breath', -20, stop=END)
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
def swell(c, te, d, g):
    """a real cymbal played backwards: it grows and stops exactly at te"""
    y = soxr.resample(orch.hit('crash'), orch.SR, SR)[:int(d * SR)][::-1].copy(); y *= (np.linspace(0, 1, len(y)) ** 2.2)[:, None] if y.ndim == 2 else np.linspace(0, 1, len(y)) ** 2.2; m = int(.006 * SR); f = np.linspace(1, 0, m); y[-m:] *= f[:, None] if y.ndim == 2 else f; c.put(y, te - d, g)
def waltz(c, a, b, q=.24, k=0, v=1.0, det=0, old_=False):
    """the music of the endless credits (our own little tune in F), it gets older every time we hear it"""
    tune = ((0, 81, 2), (2, 84, 1), (3, 86, 2), (5, 84, 1), (6, 82, 1), (7, 81, 1), (8, 79, 1), (9, 77, 3), (12, 79, 2), (14, 82, 1), (15, 84, 2), (17, 82, 1), (18, 81, 1), (19, 79, 1), (20, 76, 1), (21, 77, 3)); bass = (41, 46, 48, 41, 43, 48, 46, 41); ch = ((57, 60), (58, 62), (58, 64), (57, 60), (58, 62), (58, 64), (58, 62), (57, 60)); n = int((b - a) / q) + 1
    for u, m, d in tune:
        u -= k
        if 0 <= u < n - .3: t = a + u * q; c.n('glock', t, m + 12, .5, .5 * v); (c.n('fl_sus', t, m, d * q * .95, .50 * v, legato=True, att=.02) if not old_ else c.n('harp', t, m, .8, .4 * v))
    for i in range(n):
        g = i + k; t = a + i * q; w = (g // 3) % 8; (c.n('vln_pizz' if old_ else 'harp', t, bass[w] + 12, .3, .5 * v) if g % 3 == 0 else [c.n('vln_pizz', t, m, .1, .34 * v) for m in ch[w]])
def music():
    s = lambda k, q: C[k] + q
    c = Cue(0, C['s1'] + .02, .32, 2.0, fade=.02); braam(c, .02, .60, .95, 38); [c.n('vc_trem', .55, m, 1.75, .45) for m in (50, 51)]; [c.n('vln_trem', .55, m, 1.75, .35) for m in (74, 75)]; c.n('vc_sus', .6, 38, 1.7, .4, att=.3); c.done(-16)
    a = L['02'] + W['02']['len'] - .22; c = Cue(a, C['s2'] + .30, .35, 1.8, fade=.02); [c.n('harp', a + .035 * i, m, .8, .55) for i, m in enumerate((65, 69, 72, 77, 81, 84, 89))]; c.n('glock', a + .26, 96, .5, .5); c.done(-19)
    g = L['04'] + W['04']['words'][0]['start']; c = Cue(C['s2'] + .36, L['04'] - .05, .30, 2.0, fade=.05); waltz(c, C['s2'] + .40, L['04'] - .05); c.done(-19.5)
    c = Cue(L['04'] + .10, C['s4'] + .02, .40, 2.4, fade=.03); [c.n('vln_trem', L['04'] + .55, m, .8, .4) for m in (65, 68, 74)]; [c.n('hrn_sus', L['04'] + .55, m, .7, .4, att=.05) for m in (56, 59)]; c.n('glock', L['04'] + .60, 92, .6, .4); c.done(-20)
    c = Cue(C['s4'], C['s5'], .30, 1.8, fade=.02); waltz(c, C['s4'] + .02, C['s5'], .36, 0, .9, 0, True); [c.n('vc_trem', C['s4'], m, C['s5'] - C['s4'], .3) for m in (53, 54)]; c.done(-20)
    a = C['s5']; b = C['s6']; r = a + 1.0; c = Cue(a, b + .46, .42, 2.8, fade=.012)                                   # one year: harp, then the whole room opens
    [c.n('harp', a + .02 + .028 * i, m, 1.0, .6) for i, m in enumerate((53, 57, 60, 65, 69, 72, 77, 81, 84, 89))]; waltz(c, a + .34, r + .1, .30, 0, .9, 0, True)
    for i, (t, ms, lo) in enumerate(((r, (65, 69, 72, 77), 41), (r + .85, (65, 70, 74, 77), 46), (r + 1.70, (67, 70, 76, 79), 48))): d = .95 if i < 2 else b + .44 - t; [c.n('vln_sus', t, m + (12 if m < 72 else 0), d, .62, legato=True, att=.12) for m in ms[1:]]; [c.n('hrn_sus', t, m - 12, d, .55, legato=True, att=.10) for m in ms[:3]]; c.n('vc_sus', t, lo, d, .7, legato=True, att=.08); c.n('cb_sus', t, lo - 12, d, .6, legato=True, att=.08); c.n('glock', t + .02, ms[-1] + 12, .8, .4)
    swell(c, r + .02, .9, .30); c.done(-17)
    a = s('s6', .60); c = Cue(a, s('s7', .25), .30, 1.6, fade=.01); q = rec('424927', .3, 1.6, 1.0, 60, 9000, fo=.02); n_ = int((s('s7', .24) - a) * SR); q = np.resize(q, n_) * np.linspace(.12, 1, n_) ** 1.5; c.put(q, a, .8); [c.n('vln_trem', a, m, s('s7', .25) - a, .5) for m in (74, 75, 80)]; c.done(-17)
    h = s('s7', .26); e = C['s9']; cut = L['07'] + W['07']['words'][1]['start'] - .16; c = Cue(h - .02, cut, .34, 2.2, fade=.02); braam(c, h, .75, 1.0, 38)                 # she is the hero: brass, then drums under every step of the strings
    for i, (t, m) in enumerate(((h + .55, 62), (h + .72, 65), (h + .89, 69))): c.n('hrn_sus', t, m, .20 if i < 2 else .9, .9, att=.01); c.n('tpt_sus', t, m + 12, .20 if i < 2 else .9, .75, att=.01)
    k = 0; t = C['s8']
    while t < cut - .03: m = (50, 50, 53, 50, 50, 55, 50, 53)[k % 8]; c.n('vc_sus', t, m, .10, .75 if k % 4 else 1, att=.006, rel=.05); c.n('vln_sus', t, m + 24, .10, .5, att=.006, rel=.05); (c.hit('timp', t, .22, midi=38) if k % 4 == 0 else None); t += .125; k += 1
    [c.n('tbn_sus', C['s8'], m, cut - C['s8'], .5, att=.05) for m in (50, 57)]; c.done(-14.5)
    b2 = wd('07', 2); c = Cue(cut, e, .34, 2.0, fade=.012); sting(c, cut + .01, .30, .85, (38, 45, 50, 57, 62)); [c.n('vln_trem', cut + .1, m, b2 - cut, .5) for m in (74, 77)]; braam(c, b2, .9, 1.0, 38); [c.n('hrn_sus', b2, m, e - b2, .9, att=.01) for m in (62, 65, 69)]; c.done(-14)
    a, b = C['s9'], C['s10']; c = Cue(a, b, .24, 1.5, fade=.01); q = .105                                             # everybody runs
    for i in range(int((b - a) / q)): t = a + i * q; m = (86, 85, 83, 81, 80, 78, 77, 75, 74, 77, 80, 83, 86, 85, 83, 81)[i % 16]; c.n('vln_sus', t, m, .09, .85, att=.006, rel=.04); c.n('xylo', t, m + 12, .1, .6); (c.n('tuba_sus', t, (38, 45)[(i // 2) % 2], .09, .9, att=.004) if i % 2 == 0 else c.n('hrn_stac', t, 62, .08, .8)); (c.hit('snare', t, .10) if i % 2 else None)
    c.done(-15.5)
    a, b = C['s10'], C['s11']; c = Cue(a, b + .5, .45, 3.0, ring=.5); [c.n('tbn_sus', a + .02, m, 1.1, 1.0, att=.004) for m in (46, 53, 58)]; [c.n('hrn_sus', a + .02, m, 1.1, .95, att=.004) for m in (62, 65)]; [c.n('tpt_sus', a + .02, m, 1.1, .9, att=.004) for m in (70, 74, 77)]; c.n('tuba_sus', a + .02, 34, 1.1, 1.0, att=.004); c.n('cb_sus', a + .02, 34, 1.1, .9, att=.004); c.hit('timp', a + .02, .6, midi=41); c.hit('bass', a + .02, .5); c.hit('crash', a + .02, .5); c.done(-13.5)
    c = Cue(L['08'], C['s12'], .30, 1.8, fade=.05)                                                                   # one sad clarinet note after every word
    for i, m in enumerate((65, 62, 58)): t = wd('08', i) + (W['08']['words'][i]['end'] - W['08']['words'][i]['start']) * .8 if 'end' in W['08']['words'][i] else wd('08', i) + .5; c.n('cl_stac', t, m, .34, .75); c.n('vln_pizz', t, m, .1, .5); c.n('bsn_stac', t, m - 24, .1, .6)
    c.done(-21)
    a = C['s12']; c = Cue(a, a + 1.75, .30, 1.8, fade=.10); [c.n('vln_pizz', a + .05 * i, m, .08, .7) for i, m in enumerate((65, 69, 72, 77, 81, 84, 89, 93))]; [c.n('harp', L['09'] + .60 + .04 * i, m, .8, .55) for i, m in enumerate((77, 81, 84, 89, 93))]; c.n('glock', L['09'] + 1.2, 101, .6, .5); c.done(-19)
    a = s('s12', 1.45); c = Cue(a, END, .30, 2.0, fade=.01); [c.n('vc_trem', a, m, END - a, .55) for m in (38, 39)]; [c.n('vln_trem', a + .2, m, END - a, .4) for m in (74, 75)]; swell(c, END, .85, .30); c.done(-19)

# ================================================================ mix
SPEECH = {'01': -9.5, '02': -10.0, '03': -10.0, '04': -11.0, '05': -10.5, '06': -11.0, '07': -8.0, '08': -10.0, '09': -10.0, '10': -8.5}; DUCK = {'01': -7, '02': -6, '03': -5, '04': -4, '05': -5, '06': -4, '07': -6, '08': -3, '09': -4, '10': -3}
def bed():
    def loop(f, g, lo, hi, sp=1.0): x, sr = sf.read(next(d for d in RD if os.path.exists(d + f + '.wav')) + f + '.wav', dtype='float64'); x = x if x.ndim == 1 else x.mean(1); x = soxr.resample(x, sr * sp, SR); x = ss.sosfilt(ss.butter(2, (lo / (SR / 2), hi / (SR / 2)), 'bandpass', output='sos'), x); k = int(.8 * SR); w = np.linspace(0, 1, k); y = x[:-k].copy(); y[:k] = y[:k] * w + x[-k:] * (1 - w); y = np.tile(y, N // len(y) + 2); y = np.stack([y[:N], np.roll(y, 9377)[:N]], 1); return y * db(g) / (np.sqrt((y ** 2).mean()) + 1e-9)
    return loop('45642', -44, 120, 1200, .7)                                  # the quiet room at night
def main():
    effects(); music(); voice, mk = np.zeros((N, 2)), np.zeros(N)
    for k, t in L.items(): x = st2(sf.read(f'{V}/final_{k}.wav', dtype='float64')[0]); n = W[k]['len']; MX.add(voice, x, t, db(SPEECH[k] - MX.talk_level(x[:int(n * SR)]))); i, j = int(t * SR), min(N, int((t + n) * SR)); mk[i:j] = np.minimum(mk[i:j], DUCK[k])
    sm = lambda x, q: ss.sosfiltfilt(ss.butter(1, 1 / (2 * pi * q) / (SR / 2), output='sos'), np.concatenate([x[-SR:], x, x[:SR]]))[SR:-SR]; dm = sm(np.concatenate([mk[int(.05 * SR):], mk[:int(.05 * SR)]]), .03); quiet = [(C['s6'] + .49, C['s6'] + .59)]; gate = MX.ramp_gate(N, quiet, fall=.05)
    low = ss.butter(1, 125 / (SR / 2), output='sos'); sfx = HITS * db(dm * .5)[:, None] + bed(); mus = MUS * db(dm)[:, None]; sfx, mus = (x * gate[:, None] for x in (sfx, mus)); sfx, mus = (x - .50 * ss.sosfiltfilt(low, x, axis=0) for x in (sfx, mus)); res = {}
    for name, y in (('mix', sfx + mus + voice), ('mix_nomusic', sfx + voice)): y, lu, tp = MX.master(y, -14.0); sf.write(f'{B}/{name}.wav', y, SR, subtype='PCM_24'); res[name] = y; print(f'{name}.wav {len(y) / SR:.3f} s {lu:.1f} LUFS true peak {tp:.2f} dB, {len(LOG)} sounds')
    pv, po, pm = MX.phone(voice), MX.phone(sfx + mus), MX.phone(sfx + mus + voice)
    for k, t in sorted(L.items(), key=lambda q: q[1]): i, j = int(t * SR), min(N, int(le(k) * SR)); m = 960; a = (pv[i:j][:(j - i) // m * m].reshape(-1, m) ** 2).mean(1); b = (po[i:j][:(j - i) // m * m].reshape(-1, m) ** 2).mean(1); on = a > a.max() * .03; q = 10 * np.log10(a[on].mean() / (b[on].mean() + 1e-12)); print(f'  line {k} {t:6.2f}-{le(k):5.2f}: voice {q:+.0f} dB over the rest on a phone' + ('' if q >= 7 else '   <-- LOOK'))
    for t, name, x, t2 in sorted(LOG, key=lambda q: q[0]):
        i, j = int(t2 * SR), min(N, int((t2 + .5) * SR)); px = MX.phone(np.concatenate([x, np.zeros((SR, 2))]))[:j - i]; m = 2400; e = np.convolve(px ** 2, np.ones(m) / m, 'same'); p = int(np.argmax(e)); rest = pm[i:j][:len(px)] - px * gate[i:j][:len(px)]; q = 10 * np.log10(e[p] / (np.convolve(rest ** 2, np.ones(m) / m, 'same')[p] + 1e-12))
        if q < -9 or 'all' in sys.argv: print(f'  sound {t:6.2f} {name:24s} {q:+4.0f} dB against the rest' + ('   (hidden)' if q < -9 else ''))
    y = res['mix'].mean(1); n = 24000; print('  loudness every half second:', ' '.join(f'{10 * np.log10((pm[i:i + n] ** 2).mean() + 1e-12):.0f}' for i in range(0, N - n, n))); z = np.concatenate([y[-4800:], y[:4800]]); d = np.abs(np.diff(z)); print(f'  loop point: step {d[4799]:.4f} (normal steps there {np.percentile(d[4300:5300], 95):.4f})')
if __name__ == '__main__': main()
