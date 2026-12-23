# sound36.py (p36, WHEN MOM TAKES OFF HER SLIPPER): every sound, the music and the mix in one file.   python3 sound34.py [check]
#   Real recordings: CC0 clips (FSD50K, build/real/src.json), finished effects of p29-p32, the real orchestra (VSCO 2 CE, CC0).
#   Music: all original.
import sys, os, json, math, importlib.util
sys.dont_write_bytecode = True; sys.path[:0] = ['/home/claude/p36', '/home/claude/bl']
import numpy as np, soundfile as sf, scipy.signal as ss, soxr
import foley29 as F
from foley29 import SR, T, pk, bp, lp, hp, put, modal, burst, grit, room, lay, thud, sweep_noise, smooth, BED
import orch
_sp = importlib.util.spec_from_file_location('mix32', '/home/claude/p32/mix.py'); MX = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(MX)
from numpy import pi
P = '/home/claude/p36'; B = P + '/build'; V = P + '/v'; db = MX.db
D = json.load(open(B + '/timeline.json')); C, DU, L = D['cuts'], D['dur'], D['lines']; W = json.load(open(B + '/voices.json'))['lines']; END = D['end']; N = int(round(END * SR))
wd = lambda k, n: L[k] + W[k]['words'][min(n, len(W[k]['words']) - 1)]['start']; le = lambda k: L[k] + W[k]['len']
RD = [B + '/real/', '/home/claude/p35/build/real/'] + [f'/home/claude/{p}/build/real/' for p in ('p33', 'p32', 'p31', 'p30', 'p29')]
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
r0 = np.random.default_rng(36)
def click(): return room(pk(modal(burst(1.2, r0, 700, 6000), [(520, .03, 1.), (1300, .02, .7), (2700, .012, .4)], .12)), .25, .9)
def bonk(): return room(lay(.5, (pk(modal(burst(1.2, r0, 120, 2400), [(148, .07, 1.), (263, .05, .7), (540, .03, .45), (1150, .015, .3)], .3)), 0, 1.)), .18)
def bricks(d, n, seed=2):
    """bricks that fall on the street: short dry clacks, many at first"""
    q = np.random.default_rng(seed); o = np.zeros(int((d + .4) * SR))
    for t in np.sort(q.uniform(0, 1, n) ** 1.5 * d): f = q.uniform(260, 620); y = pk(modal(burst(.8, q, 200, 5200), [(f, .030, 1.), (f * 2.3, .020, .7), (f * 4.1, .012, .5)], .12)) * q.uniform(.25, 1); k = int(t * SR); o[k:k + len(y)] += y[:len(o) - k]
    return room(grit(o, 3), .22)
def clang(a=1.0): return room(lay(1.6, (pk(modal(burst(2.0, r0, 150, 5000), [(96, .50, 1.), (187, .42, .8), (301, .33, .7), (468, .25, .5), (733, .18, .4), (1240, .10, .3)], 1.4)), 0, a), (pk(rec('391492', .0, 1.4, .55, 50, 6000, fo=.6)), 0, .5)), .35, 1.2)
def flap(k=0): q = np.random.default_rng(40 + k); return room(lay(.16, (pk(modal(burst(.9, q, 90, 1500), [(128 + 9 * (k % 3), .035, 1.), (240, .022, .5)], .1)), 0, 1.), (pk(sweep_noise(.07, lambda u: 900 + 900 * u, 1.0, q, lambda u: np.sin(pi * u))), .0, .35)), .10)
def whoom(d=.9): return room(lay(d + .3, (pk(sweep_noise(d, lambda u: 180 + 1700 * u ** 2, 1.0, r0, lambda u: u ** 1.6 * (1 - u) ** .15)), 0, 1.)), .2)
def zoomby(d=.8): return room(lay(d + .2, (pk(sweep_noise(d, lambda u: 2600 * np.exp(-2.2 * u) + 260, .8, r0, lambda u: np.sin(pi * u ** .45) ** 1.2)), 0, 1.)), .2)
def breath(d=.8, out=False): return room(pk(sweep_noise(d, (lambda u: 1500 - 600 * u) if out else (lambda u: 700 + 900 * u), 1.3, r0, lambda u: np.sin(pi * u) ** 1.4)), .25, .4)
def steps(a, b, dt, lv, pan=0): [ev(a + i * dt, f'step_{1 + i % 3}', lv, '', pan + (.15 if i % 2 else -.15)) for i in range(int((b - a) / dt))]

def effects():
    s = lambda k, q: C[k] + q; h = s('s0', .30)
    ev(h, rec('388329', .0, 2.4, 1.0, 28, 9000, fo=.9), -5, 'the wall explodes', -.2, 0); ev(h, 'stomp_hero', -9, '', -.2); ev(h + .12, bricks(1.5, 46), -13, 'bricks', -.2, 0); ev(h - .02, zoomby(.9), -15, 'the slipper', -.4, 0); steps(s('s0', .02), C['s1'], .20, -19); ev(s('s0', .02), 'eyes_wide', -16, 'eyes')
    steps(C['s1'], C['s2'], .20, -20)
    for i in range(24): t = s('s0', .55) + i * .195; (ev(t, flap(i), -14 + 5.5 * i / 24, 'flap' if i in (8, 20) else '', .1 + .5 * i / 24, 0) if t < C['s2'] - .05 else None)
    ev(L['03'] + 1.20, 'eyes_wide', -15, 'he understands'); ev(L['03'] - .08, 'gulp_quick', -20)
    ev(s('s2', .0), rec('233557', .02, .62, 1.12, 250, 9000, fo=.12), -11, 'it brakes', .3, 0); g = s('s2', 1.28); [ev(s('s2', .42) + i * .33, flap(i), -20, 'it waits', .25, 0) for i in range(3)]; [ev(s('s2', .30) + i * .42, f'step_{1 + i % 3}', -25, 'granny', -.3) for i in range(3)]
    ev(g, rec('434627', .0, .9, 1.0, 300, 12000, fo=.4), -12, 'green', .4, 0); ev(g + .10, zoomby(.7), -7, 'ZOOM', .1, 0); ev(g + .10, 'hero_whoosh', -9, '', .1); ev(g + .30, 'blanket_fly', -17, 'granny turns', -.3, stop=C['s3'])
    k = s('s3', 2.02); ev(s('s3', .02), 'phew', -17, 'out of breath', -.3); ev(s('s3', .28), breath(.35, True), -21, '', .3, 0)
    for q in (0, .17): ev(k + q, clang(.6), -13, 'knock' if q else 'knock', .0, 0)
    ev(k + .04, 'gasp_noob', -19, '', -.3); ev(s('s3', 2.40), 'creak_1', -13, 'the door bends'); b = s('s3', 2.62); ev(b, rec('388329', .0, 2.0, .92, 28, 9000, fo=.7), -4, 'the door explodes', 0, 0, stop=C['s4'] + .45); ev(b, clang(1.), -7, '', .1, 0); ev(b, 'stomp_hero', -9); ev(b + .16, bricks(.7, 26, 5), -16, 'steel falls', .2, 0); ev(b + .02, 'eyes_wide', -15)
    a = C['s4']; ev(a, rec('151402', 3.0, 4.95, 1.1, 30, 9000, fi=.03, fo=.25), -6, 'rocket', 0, 0, stop=C['s5'] + .02); ev(a, rec('423267', 2.0, 4.2, 1.8, 60, 5000, fi=.05, fo=.2), -14, 'washing machine', 0, 0, stop=C['s5']); ev(a + .28, zoomby(.8), -13, 'and the slipper', .3, 0)
    m = C['s5']; [ev(m + .10 + i * .86, breath(.62, i % 2 == 1), -23 + (i % 2), 'breath in the helmet' if i < 2 else '', 0, 0) for i in range(3)]; ev(m + 1.15, whoom(1.25), -12, 'something comes', -.2, 0); ev(m + 2.50, 'pillow', -11, 'it lands'); ev(m + 2.50, flap(2), -13, '', 0, 0); ev(m + 2.66, 'ting', -19)
    p = C['s6']; ev(p + .04, rec('403565', .20, .46, 1.0, 60, 9000, fi=.01, fo=.03), -10, 'the phone', 0, 0); ev(p + .34, rec('403565', .20, .44, 1.0, 60, 9000, fi=.01, fo=.03), -10, 'the phone', 0, 0); ev(L['06'] - .05, click(), -21, '', 0, 0); ev(L['07'] + .60, 'deep_gulp', -23)
    f = C['s7']; ev(f + .02, zoomby(.5), -13, 'the slipper comes home', -.3, 0); ev(f + .46, flap(1), -9, 'on her foot', .1, 0); ev(f + .46, 'pillow', -14); ev(f + .62, flap(4), -16, '', .1, 0)
    ev(s('s8', .10), 'gulp_quick', -21, '', .1); [ev(s('s8', .55) + i * .43, 'mud_squish', -24, 'slime', .3) for i in range(3)]; ev(s('s9', .06), 'cloth_rustle_1', -20, 'her sock', .3)
    cw = VL_['09']; c1 = L['09'] + cw[2]['start'] - .14; c2 = L['09'] + cw[5]['start'] - .06; ev(c1 + .02, 'eyes_slide_1', -18, 'her eyes', .1)
    for i, (x, y) in enumerate(((.0, .32), (2.3, 2.6), (3.6, 3.9))): ev(c2 + .02 + i * .33, room(grit(rec('428938', x, y, .62, 70, 9000, fi=.004, fo=.04), 4), .14, .5), -17, 'he chews', -.1, 0)
    ev(c2 + .40, 'point_1', -17, 'the sock points at him', .3); ev(s('s10', .10), 'deep_gulp', -14, 'he swallows'); ev(s('s10', .02), 'boom_far', -17)
    z = C['s11']; ev(z + .22, 'pillow', -14, 'the other slipper'); ev(z + .24, whoom(.4), -18, '', 0, 0); ev(z + .74, 'ting', -8, 'TING'); ev(z + .74, rec('434627', .0, 1.0, 1.35, 500, 14000, fo=.5), -13, '', .2, 0); ev(END - .30, zoomby(.5), -8, 'into our face', 0, 0)
VL_ = {k: v['words'] for k, v in W.items()}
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
def gallop(c, a, b, q=.105, base=38, v=.85):
    """run!: xylophone and violins fall down the stairs, tuba and snare push from behind"""
    ln = (86, 85, 83, 81, 80, 78, 77, 75, 74, 77, 80, 83, 86, 85, 83, 81, 87, 86, 84, 82, 81, 79, 78, 76, 75, 78, 81, 84, 87, 90, 93, 98)
    for i in range(int((b - a) / q)):
        t = a + i * q; m = ln[i % 32]; r = base + (1 if (i // 16) % 2 else 0); c.n('vln_sus', t, min(86, m), .09, v, att=.006, rel=.04); c.n('xylo', t, min(108, m + 12), .1, .55 * v)
        if i % 2 == 0: c.n('tuba_sus', t, (r, r + 7)[(i // 2) % 2], .09, .95 * v, att=.004); c.n('vc_sus', t, r + 12, .09, .7 * v, att=.006, rel=.05)
        else: c.n('hrn_stac', t, r + 24, .08, .75 * v); c.hit('snare', t, .09)
def music():
    s = lambda k, q: C[k] + q; h = s('s0', .30)
    c = Cue(0, h + .02, .30, 1.4, fade=.02); braam(c, .0, .32, .8, 38); swell(c, h, .28, .5); c.done(-16)
    e = L['03'] - .06; c = Cue(h, e, .24, 1.6, fade=.03); sting(c, h, .30, .95, (38, 45, 50, 56, 62)); gallop(c, h + .30, e); c.done(-16)
    c = Cue(e, C['s2'] + .02, .26, 1.6, fade=.03); k = L['03'] + 1.20; [c.n('vln_pizz', t, m, .08, .55) for i in range(int((k - e) / .21)) for t, m in ((e + i * .21, (62, 65)[i % 2]),)]; sting(c, k, .22, .85, (39, 46, 51, 57, 63)); gallop(c, k + .22, C['s2'], v=.8, base=39); c.done(-17)
    a = s('s2', .34); g = s('s2', 1.28); c = Cue(a, g, .34, 1.6, fade=.02)                                             # waiting-room music for a slipper
    for i, m in enumerate((77, 81, 84, 82, 79, 76, 77)): t = a + i * .135; (c.n('fl_sus', t, m, .16, .5, att=.01, rel=.05), c.n('glock', t, m + 12, .2, .35)) if t < g - .05 else None
    for i in range(4): t = a + i * .27; (c.n('vln_pizz', t, 60, .1, .5), c.n('vln_pizz', t + .135, 65, .1, .4), c.n('harp', t, 53, .3, .6)) if t < g - .05 else None
    c.done(-20); c = Cue(g + .10, C['s3'], .26, 1.4, fade=.02); gallop(c, g + .10, C['s3'], v=.8, base=40); c.done(-17)
    a = C['s3']; k = s('s3', 2.02); b = s('s3', 2.62); c = Cue(a, k, .40, 2.4, fade=.03); [c.n('vc_sus', a + .1, m, k - a - .1, .45, att=.4) for m in (38, 45)]; [c.n('harp', L['04'] + 1.10 + .06 * i, m, .6, .4) for i, m in enumerate((74, 78, 81, 86))]; c.done(-22)
    c = Cue(k + .30, b, .35, 1.8, fade=.012); [c.n('vln_trem', k + .3, m, b - k - .3, .6) for m in (74, 75, 80)]; [c.n('vc_trem', k + .3, m, b - k - .3, .6) for m in (38, 39)]; swell(c, b, .30, .5); c.done(-17)
    c = Cue(b, C['s4'] + .05, .34, 2.0, fade=.03); braam(c, b, .60, 1.0, 38); sting(c, b, .30, .9, (38, 45, 50, 57, 63)); c.done(-13.5)
    a = C['s4']; e = C['s5']; c = Cue(a, e + .05, .36, 2.2, fade=.05)                                                 # up, up, up
    for i, m in enumerate((62, 66, 69, 74, 78, 81)): t = a + i * .17; c.n('tpt_sus', t, m, .18 if i < 5 else .35, .85, att=.008); c.n('hrn_sus', t, max(36, m - 14), .18 if i < 5 else .35, .85, att=.008); c.n('vln_sus', t, m + 5, .16, .6, att=.01); (c.hit('timp', t, .28, midi=38 + (i % 2) * 7) if i % 2 == 0 else c.hit('snare', t, .12))
    c.done(-15)
    a = C['s5']; e = s('s5', 2.46); c = Cue(a + .05, e, .62, 4.5, fade=.10)                                            # the Moon: almost nothing
    [c.n('vln_sus', a + .1, m, e - a, .38, att=.5, legato=True) for m in (74, 81, 86)]; [c.n('harp', a + .15 + i * .42, m, 1.2, .42) for i, m in enumerate((62, 69, 76, 81, 85))]; [c.n('glock', a + .57 + i * .84, m, 1., .28) for i, m in enumerate((93, 98))]; c.n('vc_sus', a + .1, 50, e - a, .35, att=.5, legato=True); c.done(-21)
    c = Cue(s('s5', 2.62), C['s6'] + .02, .30, 1.6, fade=.03); [c.n('vln_trem', s('s5', 2.62), m, .5, .5) for m in (68, 74, 75)]; c.n('vln_pizz', s('s5', 2.62), 62, .1, .7); c.done(-19)
    p = C['s6']; c = Cue(p + .02, p + .60, .20, 1.0, fade=.02)                                                          # her ring tone
    for i, m in enumerate((84, 88, 91, 88)): [c.n('glock', p + x + i * .062, m + 12, .1, .6) for x in (.04, .34)]
    c.done(-19); c = Cue(L['06'] + 1.0, C['s7'], .34, 1.8, fade=.05); y = L['07']; [c.n('bsn_stac', y + q, m, .14, .8) for q, m in ((-.42, 53), (-.21, 52))]; [c.n('tbn_sus', y + .92 + .16 * i, m, .18 if i < 1 else .30, .6, att=.03) for i, m in enumerate((53, 46))] if y + 1.2 < C['s7'] else None; c.n('vln_pizz', y - .42, 65, .1, .6); c.n('vln_pizz', y - .21, 64, .1, .6); c.done(-20)
    a = C['s7']; cw = VL_['09']; c1 = L['09'] + cw[2]['start'] - .14; c2 = L['09'] + cw[5]['start'] - .06; c = Cue(a, c1, .34, 2.0, fade=.10); [c.n('harp', a + .30 + .025 * i, m, .8, .5) for i, m in enumerate((53, 60, 65, 69, 72, 77, 81, 84))]; waltz(c, a + .48, c1, .235, 0, .95); [c.n('vln_sus', a + .48 + i * .705, m, .72, .40, legato=True, att=.12) for i in range(int((c1 - a - .48) / .705)) for m in ((69, 72), (70, 74), (70, 76), (69, 77))[i % 4]]; c.done(-20)
    c = Cue(c1, c2, .36, 2.0, fade=.05); [c.n('vc_sus', c1, m, c2 - c1, .55, att=.15) for m in (39, 45)]; [c.n('vln_trem', c1 + .2, m, c2 - c1 - .2, .45) for m in (69, 75)]; [stroke(c, c1 + .42 + i * .30, i, .55, .14) for i in range(3)]; c.done(-20)
    a = C['s10']; b = C['s11']; c = Cue(a, b + .05, .32, 1.8, fade=.04); [c.n('vln_trem', a, m, b - a, .5) for m in (74, 75, 80)]; [c.hit('timp', a + .12 + x, .35, midi=38) for x in (0, .18, .62, .80)]; [c.n('vc_trem', a, m, b - a, .5) for m in (38, 39)]; c.done(-19)
    a = b; g = s('s11', .74); c = Cue(a, END, .36, 2.0, fade=.008)                                                       # the last duel: Mom's own notes, then the big swell into frame one
    [stroke(c, a + .05 + i * .23, i, .60 + .10 * i, .17) for i in range(3)]; [c.n('hrn_sus', g, m, END - g, .8, att=.02) for m in (50, 57, 60)]; [c.n('tbn_sus', g, m, END - g, .75, att=.02) for m in (45, 50)]; c.n('tuba_sus', g, 38, END - g, .8, att=.02); [c.n('vln_trem', g, m, END - g, .6) for m in (74, 81, 86)]; swell(c, END, .60, .55); c.done(-15)

# ================================================================ mix
SPEECH = {'01': -10.5, '02': -8.0, '03': -8.0, '04': -9.5, '05': -10.5, '06': -9.0, '07': -10.0, '08': -9.5, '09': -8.5, '10': -9.5}; DUCK = {'01': -4, '02': -8, '03': -7, '04': -4, '05': -4, '06': -4, '07': -3, '08': -5, '09': -5, '10': -4}
def bed():
    def loop(f, g, lo, hi, sp=1.0): x, sr = sf.read(next(d for d in RD if os.path.exists(d + f + '.wav')) + f + '.wav', dtype='float64'); x = x if x.ndim == 1 else x.mean(1); x = soxr.resample(x, sr * sp, SR); x = ss.sosfilt(ss.butter(2, (lo / (SR / 2), hi / (SR / 2)), 'bandpass', output='sos'), x); k = int(.8 * SR); w = np.linspace(0, 1, k); y = x[:-k].copy(); y[:k] = y[:k] * w + x[-k:] * (1 - w); y = np.tile(y, N // len(y) + 2); y = np.stack([y[:N], np.roll(y, 9377)[:N]], 1); return y * db(g) / (np.sqrt((y ** 2).mean()) + 1e-9)
    return loop('45642', -44, 120, 1200, .7)                                  # the quiet room at night
def main():
    effects(); music(); voice, mk = np.zeros((N, 2)), np.zeros(N)
    for k, t in L.items(): x = st2(sf.read(f'{V}/final_{k}.wav', dtype='float64')[0]); n = W[k]['len']; MX.add(voice, x, t, db(SPEECH[k] - MX.talk_level(x[:int(n * SR)]))); i, j = int(t * SR), min(N, int((t + n) * SR)); mk[i:j] = np.minimum(mk[i:j], DUCK[k])
    sm = lambda x, q: ss.sosfiltfilt(ss.butter(1, 1 / (2 * pi * q) / (SR / 2), output='sos'), np.concatenate([x[-SR:], x, x[:SR]]))[SR:-SR]; dm = sm(np.concatenate([mk[int(.05 * SR):], mk[:int(.05 * SR)]]), .03); quiet = [(C['s3'] + 1.96, C['s3'] + 2.01)]; gate = MX.ramp_gate(N, quiet, fall=.05)
    low = ss.butter(1, 125 / (SR / 2), output='sos'); sfx = HITS * db(dm * .5)[:, None] + bed(); mus = MUS * db(dm)[:, None]; sfx, mus = (x * gate[:, None] for x in (sfx, mus)); sfx, mus = (x - .50 * ss.sosfiltfilt(low, x, axis=0) for x in (sfx, mus)); res = {}
    for name, y in (('mix', sfx + mus + voice), ('mix_nomusic', sfx + voice)): y, lu, tp = MX.master(y, -14.0); sf.write(f'{B}/{name}.wav', y, SR, subtype='PCM_24'); res[name] = y; print(f'{name}.wav {len(y) / SR:.3f} s {lu:.1f} LUFS true peak {tp:.2f} dB, {len(LOG)} sounds')
    pv, po, pm = MX.phone(voice), MX.phone(sfx + mus), MX.phone(sfx + mus + voice)
    for k, t in sorted(L.items(), key=lambda q: q[1]): i, j = int(t * SR), min(N, int(le(k) * SR)); m = 960; a = (pv[i:j][:(j - i) // m * m].reshape(-1, m) ** 2).mean(1); b = (po[i:j][:(j - i) // m * m].reshape(-1, m) ** 2).mean(1); on = a > a.max() * .03; q = 10 * np.log10(a[on].mean() / (b[on].mean() + 1e-12)); print(f'  line {k} {t:6.2f}-{le(k):5.2f}: voice {q:+.0f} dB over the rest on a phone' + ('' if q >= 7 else '   <-- LOOK'))
    for t, name, x, t2 in sorted(LOG, key=lambda q: q[0]):
        i, j = int(t2 * SR), min(N, int((t2 + .5) * SR)); px = MX.phone(np.concatenate([x, np.zeros((SR, 2))]))[:j - i]; m = 2400; e = np.convolve(px ** 2, np.ones(m) / m, 'same'); p = int(np.argmax(e)); rest = pm[i:j][:len(px)] - px * gate[i:j][:len(px)]; q = 10 * np.log10(e[p] / (np.convolve(rest ** 2, np.ones(m) / m, 'same')[p] + 1e-12))
        if q < -9 or 'all' in sys.argv: print(f'  sound {t:6.2f} {name:24s} {q:+4.0f} dB against the rest' + ('   (hidden)' if q < -9 else ''))
    y = res['mix'].mean(1); n = 24000; print('  loudness every half second:', ' '.join(f'{10 * np.log10((pm[i:i + n] ** 2).mean() + 1e-12):.0f}' for i in range(0, N - n, n))); z = np.concatenate([y[-4800:], y[:4800]]); d = np.abs(np.diff(z)); print(f'  loop point: step {d[4799]:.4f} (normal steps there {np.percentile(d[4300:5300], 95):.4f})')
if __name__ == '__main__': main()
