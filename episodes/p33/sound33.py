# sound33.py (p33, SANTA PICKED THE WRONG HOUSE): every sound, the music and the mix in one file.   python3 sound33.py [check]
#   Real recordings: CC0 clips (FSD50K, build/real/src.json), finished effects of p29-p32, the real orchestra (VSCO 2 CE, CC0).
#   Music: Jingle Bells (J. Pierpont 1857), Dance of the Sugar Plum Fairy (Tchaikovsky 1892), We Wish You a Merry Christmas (traditional): all public domain, played by our own orchestra.
import sys, os, json, math, importlib.util
sys.dont_write_bytecode = True; sys.path[:0] = ['/home/claude/p33', '/home/claude/bl']
import numpy as np, soundfile as sf, scipy.signal as ss, soxr
import foley29 as F
from foley29 import SR, T, pk, bp, lp, hp, put, modal, burst, grit, room, lay, thud, sweep_noise, smooth, BED
import orch
_sp = importlib.util.spec_from_file_location('mix32', '/home/claude/p32/mix.py'); MX = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(MX)
from numpy import pi
P = '/home/claude/p33'; B = P + '/build'; V = P + '/v'; db = MX.db
D = json.load(open(B + '/timeline.json')); C, DU, L = D['cuts'], D['dur'], D['lines']; W = json.load(open(B + '/voices.json'))['lines']; END = D['end']; N = int(round(END * SR))
wd = lambda k, n: L[k] + W[k]['words'][min(n, len(W[k]['words']) - 1)]['start']; le = lambda k: L[k] + W[k]['len']
RD = [B + '/real/'] + [f'/home/claude/{p}/build/real/' for p in ('p32', 'p31', 'p30', 'p29')]
def rec(cid, *a, **k): F.REAL = next(d for d in RD if os.path.exists(d + cid + '.wav')); return F.rec(cid, *a, **k)
_IX = {p: json.load(open(f'/home/claude/{p}/build/fx/index.json')) for p in ('p32', 'p31', 'p30', 'p29')}
def old(name):
    p = next(q for q in _IX if name in _IX[q]); x = sf.read(f'/home/claude/{p}/build/fx/{name}.wav', dtype='float64')[0]; return x, _IX[p][name]['hit']
def st2(x): return np.stack([x, x], 1) if x.ndim == 1 else x
def rb(x, tempo=1.0, semis=0.0, formant=False):
    import subprocess; q = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f"apad=pad_dur=0.3,rubberband=tempo={tempo}:pitch={2 ** (semis / 12):.6f}:pitchq=quality:transients=smooth:window=short:formant={'preserved' if formant else 'shifted'}", '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True); return np.frombuffer(q.stdout, np.float32).astype(np.float64)[:int(len(x) / tempo)]
def env(x, pts): t = np.arange(len(x)) / SR; g = np.interp(t, *zip(*pts)); return x * (g if x.ndim == 1 else g[:, None])
HITS = np.zeros((N, 2)); LOG = []
def ev(t, x, lv, name='', pan=0.0, hit=None, stop=None):
    """a sound whose hit sits exactly on time t; lv = loudness on a phone speaker in dB; stop = cut it softly at this time"""
    if isinstance(x, str): name = name or x; x, hit = old(x) if hit is None else (old(x)[0], hit)
    x = st2(x) * db(lv - MX.loud(st2(x))); x = MX.panned(x, pan) if pan else x; h = hit or 0.0; t2 = max(0.0, t - h)
    if stop is not None: n = max(200, int((stop - t2) * SR)); x = x[:n].copy(); k = min(len(x), int(.05 * SR)); x[-k:] *= np.linspace(1, 0, k)[:, None]
    MX.add(HITS, x, t2); LOG.append((t, name, x, t2))

# ================================================================ the new sounds
r0 = np.random.default_rng(33)
PIPE_ = [(176, .55, 1.), (301, .50, .9), (447, .42, .8), (655, .34, .7), (930, .26, .55), (1420, .18, .4), (2210, .11, .25)]
def clang(sd, f=1.0): return pk(modal(burst(3, np.random.default_rng(sd), 100, 7000), [(q * f, t, g) for q, t, g in PIPE_], .7))          # a stovepipe
def plop(sd, sp=.62, big=1.0): return room(grit(lay(1.0, (rec('434143', .42, .95, sp, 70, fo=.2), 0, 1.), (thud(66, 120, .09, .35), 0, .9 * big), (clang(sd, .9) * .8, .01, .55 * big)), .4, 4), .14, .5)
def squeak(a, b, sp=.85): return room(rec('347353', a, b, sp, 180, 9000, fi=.01, fo=.05), .10)
def slurp(sp=.8): return room(lay(.9, (rec('167454', 2.3, 2.95, sp, 90, fi=.02, fo=.1), 0, 1.), (old('deep_gulp')[0].mean(1), .05, .7)), .10)
def slide(d):
    t = T(d); wet = np.concatenate([rec('178021', a, a + .42, .85, 120, 9000, fi=.02, fo=.06) for a in (4.4, 5.2, 9.0, 12.0, 4.9)])[:len(t)]; wet = np.pad(wet, (0, len(t) - len(wet))); rush = pk(sweep_noise(d, lambda u: 420 + 900 * u, .8, r0, lambda u: np.minimum(1, u * 9) * (1 - u) ** .3)); low = pk(bp(r0.normal(0, 1, len(t)) * (.6 + .4 * smooth(len(t), 14, r0)).clip(.1, 1.4), 60, 300, 1)); return room(lay(d, (wet, 0, 1.), (rush, 0, .8), (low, 0, .5)), .16, .6)
def bulge_(d): t = T(d); f = 330 * (.42) ** (t / d); y = np.sin(2 * pi * np.cumsum(f * (1 + .05 * np.sin(2 * pi * 13 * t))) / SR) * np.sin(pi * np.clip(t / d, 0, 1)) ** .5 * (.6 + .4 * np.sin(2 * pi * 13 * t)); return room(lay(d + .1, (pk(np.tanh(2 * y)), 0, .55), (rec('167454', .2, .2 + d * .75, .75, 110, 5000, fi=.03, fo=.08), 0, 1.)), .12)
def sniff(sp=.55): return room(grit(lay(.5, (rec('344692', .32, .62, sp, 120, 9000, fi=.01, fo=.05), 0, 1.), (pk(sweep_noise(.26, lambda u: 700 + 1500 * u, 1.2, r0, lambda u: np.sin(pi * u) ** .7)), 0, .7)), .4, 4), .12)
TAKE = soxr.resample(sf.read(V + '/take_08_1.wav', dtype='float64')[0], sf.info(V + '/take_08_1.wav').samplerate, SR)
def giant(a, b, semis, tempo=1.0, fo=.06):
    y = TAKE[int(a * SR):int(b * SR)].copy(); k = int(.01 * SR); y[:k] *= np.linspace(0, 1, k); y = rb(y, tempo, semis); k = int(fo * SR); y[-k:] *= np.linspace(1, 0, k); return y
def breath(d, k):
    """a whole house breathes in: a giant voice, a real gasp made huge, wind through the street, timber"""
    t = T(d); up = (t / d) ** .8; v = [giant(.0, .80, -14), giant(1.38, 2.15, -12.5), giant(1.38, 2.45, -10.5)][k]; v = v[:int((d + .02) * SR)]; ga = rec('344692', .85, 1.35, .55 - .04 * k, 90, 8000, fi=.05, fo=.1); w = pk(sweep_noise(d, lambda u: 260 + (500 + 500 * k) * u, 1.1, r0, lambda u: np.minimum(1, u * 6) * (.35 + .65 * u))); cr = old('creak_1')[0].mean(1)
    return room(grit(lay(d + .15, (pk(v), 0, 1.0), (ga, 0, .5), (w, 0, .75), (cr[:int(d * SR)], 0, .3)), .35, 3.5), .20, .8)
def choo():
    v = giant(3.98, 5.30, -11, 1.05, .4); s1 = rec('413715', .92, 1.75, .60, 60, fo=.3); s2 = rec('82538', .35, 1.1, .72, 80, fo=.2); im = old('impact')[0].mean(1); sp = rec('360942', .0, .45, .7, 70, fo=.1)
    return room(np.tanh(1.7 * pk(lay(2.3, (pk(v), 0, 1.), (s1, .0, .9), (s2, .015, .6), (im, .0, .9), (sp, .05, .6), (sp, .17, .35)))), .24, .9)
def honk(d, sd, bend=1.0):
    """a house blows its nose: real tuba, trombones and horns that slide down, lips and wet air"""
    S = orch.Score(d + .5, seed=sd); [S.note(i, 0, m, d, 1.0, att=.004, rel=.05, human=.002) for i, m in (('tuba_sus', 34), ('tuba_sus', 41), ('tbn_sus', 46), ('tbn_sus', 47), ('tbn_sus', 53), ('hrn_sus', 46))]; y = soxr.resample(S.render(verb=.05, verb_secs=.6, comp=False), orch.SR, SR).mean(1); n = int((d + .06) * SR); y = y[:n]
    t = np.arange(n) / SR; u = np.clip(t / d, 0, 1); c = -260 * bend * u ** 1.6 + 45 * np.sin(2 * pi * 11 * t) * u; q = np.cumsum(2 ** (c / 1200)); y = np.interp(q, np.arange(n), y); y = np.tanh(3.2 * pk(y)); fl = 1 - .45 * (.5 + .5 * np.sin(2 * pi * (34 - 10 * u) * t)) * np.clip(u * 2, 0, 1); air = pk(bp(np.random.default_rng(sd).normal(0, 1, n), 500, 5200, 1)) * (.5 + .5 * np.sin(2 * pi * 31 * t)); e = np.minimum(1, t / .012) * np.clip((d + .05 - t) / .07, 0, 1)
    return room(grit(lay(d + .4, (pk(y * fl) * e, 0, 1.), (air * e, 0, .28), (rec('178021', 4.4, 4.4 + d * .7, .7, 150, 7000, fi=.01, fo=.06), .0, .30)), .4, 4), .16, .55)
def snowthud(sd): q = np.random.default_rng(sd); n = int(.35 * SR); t = np.arange(n) / SR; cr = pk(bp(q.normal(0, 1, n) * (q.random(n) < .10), 900, 7000, 1)) * np.exp(-t / .07); return room(lay(.6, (thud(74, 80, .06, .3), 0, 1.), (cr, .003, .6), (old('pillow')[0].mean(1), 0, .7)), .10)
def jingle(a, b, sp=1.0, c='261006'): return room(rec(c, a, b, sp, 700, 16000, fi=.004, fo=.08), .12)

def effects():
    s = lambda k, q: C[k] + q
    ev(.30, 'stomp_hero', -8, 'eyes boom'); ev(.30, 'blink', -13); ev(.35, 'look_shing', -17); ev(0.02, jingle(.0, .32), -21, 'bells')
    ev(1.32, 'whip', -17, 'hop'); im = 1.845; ev(im, plop(1), -8.5, 'PLOP', hit=.0); ev(im + .02, 'creak_2', -20)
    for i, q in enumerate((.38, .92, 1.42)): ev(s('s1', q), squeak((.32, .95, 1.35)[i], (.75, 1.30, 1.85)[i]), (-20, -21, -19)[i], 'squeak')
    g = le('02'); ev(g + .02, plop(2, .8, .5), -15, 'slips'); ev(g + .19, slurp(.9), -11, 'swallowed'); ev(g + .24, 'whip', -18)
    ev(s('s2', .0), slide(DU['s2'] + .05), -13.5, 'slide', stop=C['s3'] + .02); ev(s('s2', .45), squeak(.32, .7, 1.2), -20); ev(s('s2', .80), slurp(1.1), -18)
    k = 1.67 / DU['s3']; ev(s('s3', .02), bulge_(.62), -15, 'bulge'); ev(s('s3', .98 / k - .10), sniff(), -11, 'sniff'); ev(s('s3', 1.22 / k - .08), sniff(.62), -10.5, 'sniff'); ev(s('s3', .32 / k), 'eyes_slide_1', -21)
    k = 1.66 / DU['s4']; ev(s('s4', .30 / k), 'pillow', -21, 'hat'); ev(s('s4', .30 / k), jingle(9.0, 9.25), -23, 'bell'); ev(s('s4', .62 / k), 'point_1', -20); ev(wd('04', 2) + .02, 'boom_far', -15, 'nose')
    k = 3.5 / DU['s5']
    for i, (a, b, lv) in enumerate(((.10, .80, -14), (1.00, 1.85, -11.5), (2.05, 3.05, -9))): ev(s('s5', a / k), breath((b - a) / k, i), lv, f'breath{i}', hit=0)
    ev(s('s5', 1.25 / k), plop(3, 1.15, .2), -19, 'snowman loses his head', -.4); ev(s('s5', 1.02 / k), 'whip', -22); [ev(s('s5', (1.05 + .14 * i + .70) / k), 'whip', -24, 'present', (-.3, .2)[i % 2]) for i in (1, 3, 5, 7)]; ev(s('s5', 2.02 / k), 'pat', -17, 'lamp', .4); ev(s('s5', 2.04 / k), clang(8, 1.6), -22, 'lamp', .4, 0)
    ev(s('s6', .065), choo(), -5.5, 'CHOO', hit=0); ev(s('s6', .14), 'flyaway', -15, 'Santa flies'); ev(s('s6', .27), 'hero_whoosh', -12, 'Noob flies past', -.5); [ev(s('s6', .30 + .11 * i), ('kick_wood_1', 'pillow', 'kick_wood_2')[i % 3], -18 - i * .5, 'presents', (-.6, .5, -.1, .7, -.4)[i]) for i in range(5)]; ev(s('s6', .42), rec('360942', .0, .45, .9, 90, fo=.1), -17, 'splat', .3, 0)
    ev(s('s7', .0), jingle(.0, DU['s7'] + DU['s8'] - .02, 1.0, '235465'), -20, 'sleigh bells', stop=C['s9'] + .10); ev(s('s7', .05), 'blanket_whoosh_2', -20)
    q = np.random.default_rng(5); [ev(s('s8', .10 + .062 * i), ('pillow', 'kick_wood_1', 'step_1', 'kick_wood_2')[i % 4], -21 - q.uniform(0, 3), 'present lands', q.uniform(-.8, .8)) for i in range(12)]
    la = .16 / 1.1; ev(s('s9', la), snowthud(1), -8, 'crash'); ev(s('s9', la), 'dad_land', -14); ev(s('s9', la - .12), 'whip', -19); [ev(s('s9', x), 'cloth_rustle_1', -22, 'legs') for x in (.26, .40)]; ev(s('s9', .72 / 1.1), plop(4, .85, .5), -13, 'pops up'); ev(s('s9', 1.25), rec('360942', .0, .4, 1.2, 150, fo=.1), -25, 'drip', .2, 0)
    a = 0
    for i in range(1, 5):
        t = i * pi / (8.0 * 1.5) - (C['ma'] % (pi / 12))                   # her slippers (walkv: one step every pi/12 s)
        if .02 < t < .62: a += 1; ev(s('ma', t), f'slipper_flap_{a}', -14.5, 'slipper', .4 - .2 * a)
    bw = wd('09', 1) - C['ma']; ev(s('ma', .02), 'blanket_whoosh_1', -20, 'tissue'); ev(s('ma', .32), 'creak_2', -21, 'nose comes down', -.3); ev(s('ma', bw - .24), 'cloth_rustle_1', -18, 'tissue on the nose'); ev(s('ma', bw - .26), 'blanket_whoosh_2', -20)
    ev(s('mb', .05), honk(.56, 11), -7, 'HONK', hit=0); ev(s('mb', .76), honk(.38, 12, .7), -8.5, 'HONK', hit=0); ev(s('mb', .10), 'creak_1', -19, 'street rattles', .5); ev(s('mb', .12), 'drag', -20, 'slippers slide', stop=s('mb', .65)); [ev(s('mb', .30 + .13 * i), 'pillow', -25, 'snow falls', (-.6, .6, -.2, .4)[i]) for i in range(4)]
    ev(s('mc', .02), 'cloth_rustle_1', -23); ev(L['11'] - .30, 'house_hum', -19, 'it hums'); ev(L['11'] - .05, 'jaw', -22); ev(wd('11', 2) + .30, 'house_hum', -17, 'happy hum')
    ev(s('md', .10), 'eyes_wide', -17); ev(s('md', .12), 'jaw_drop', -15); ev(s('md', .60), 'gulp_quick', -21)
    ev(s('s10', .12), 'point_2', -17); ev(s('s10', .47), 'lids', -15, 'one eye opens'); ev(s('s10', .52), 'head_shake', -18, 'no no no', .4); ev(s('s10', .62), 'creak_1', -20, 'it grins')
    d = DU['s11']; [ev(s('s11', x), f'step_{1 + i % 3}', -21, 'on the roof') for i, x in enumerate((.10, .27, .44))]; ev(s('s11', .57 * d), 'whip', -20, 'hop'); ev(s('s11', .95 * d), clang(9, 1.1), -18, 'on the rim', 0, 0); ev(s('s11', .29 * d), 'lids', -20)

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
def music():
    s = lambda k, q: C[k] + q
    c = Cue(0, 1.86, .22, 1.3)                                             # two bright notes of Jingle Bells, then the eyes open
    for i, t in enumerate((0.0, .14)):
        for inst, m, v in (('glock', 90, .8), ('vln_pizz', 78, .9), ('vln_pizz', 74, .8), ('vln_pizz', 69, .7), ('xylo', 78, .5)): c.n(inst, t, m, .2, v)
    sting(c, .30, .34, .95)
    for i, m in enumerate((50, 53, 56, 53, 50, 53)): c.n('bsn_stac', .74 + .09 * i, m, .1, .55); c.n('vln_pizz', .74 + .09 * i, m + 12, .1, .5)
    for i in range(14): c.n('xylo', 1.30 + .037 * i, 62 + 2 * i, .06, .35 + .03 * i); c.n('harp', 1.30 + .037 * i, 62 + 2 * i, .1, .5)
    c.done(-15)
    e = .163; t0 = s('s1', .06); c = Cue(C['s1'], le('02') + .20, .26, 1.6)                                       # the Sugar Plum Fairy tiptoes round the chimney
    for u, m, d in ((0, 79, .5), (.5, 76, .5), (1, 79, 1), (2, 78, 1), (3, 75, 1), (4, 76, 1), (6, 74, .5), (6.5, 74, .5), (7, 74, 1), (8, 73, .5), (8.5, 73, .5), (9, 73, 1), (10, 72, .5), (10.5, 72, .5), (11, 72, 1), (12, 71, .5), (12.5, 76, .5), (13, 72, .5), (13.5, 76, .5), (14, 71, 1)): c.n('glock', t0 + u * e, m + 12, d * e, .55); c.n('harp', t0 + u * e, m, d * e, .5)
    for u in range(0, 15, 2): c.n('bsn_stac', t0 + u * e, 52 if u % 4 == 0 else 47, .12, .6); c.n('vln_pizz', t0 + u * e, 64 if u % 4 == 0 else 59, .1, .6); c.n('vln_pizz', t0 + (u + 1) * e, 67, .1, .4)
    c.done(-20)
    c = Cue(C['s2'] - .12, C['s3'] + .02, .24, 1.4)                                                                 # down the slide
    for i in range(28): m = 88 - i; t = C['s2'] - .10 + i * .040; c.n('xylo', t, m, .06, .6); c.n('vln_pizz', t, m - 12, .08, .7); (c.n('cl_stac', t, m - 24, .05, .5) if m - 24 >= 50 else None)
    for m in (50, 51, 56): c.n('vc_trem', C['s2'], m, 1.1, .7)
    c.hit('timp_roll', C['s2'], .35, k=1); c.done(-16)
    c = Cue(C['s3'], C['s4'] + .05, .22, 1.3); k = 1.67 / DU['s3']                                                  # the lump waddles down its nose; sniff; sniff
    for i, m in enumerate((62, 60, 58, 56, 54, 52, 50, 49)): c.n('bsn_stac', s('s3', .02 + .078 * i), m, .08, .8); c.n('tuba_sus', s('s3', .02 + .078 * i), m - 12, .06, .6, att=.004, rel=.04)
    for q in (.98, 1.22): t = s('s3', q / k); [c.n('vln_pizz', t, m, .1, .9) for m in (81, 82, 75)]; c.n('xylo', t, 87, .1, .7)
    for m in (62, 63): c.n('vln_trem', s('s3', 1.0), m + 12, .4, .7); c.n('vc_trem', s('s3', 1.0), m - 12, .4, .7)
    c.expr('vln_trem', [(s('s3', 1.0), .2), (C['s4'], 1.0)]); c.expr('vc_trem', [(s('s3', 1.0), .2), (C['s4'], 1.0)]); c.done(-16)
    c = Cue(C['s4'], C['s5'] + .05, .26, 1.6); no = wd('04', 2)                                                     # "That's its NOSE!"
    for m in (50, 51): c.n('vc_trem', C['s4'], m, no - C['s4'], .55); c.n('vln_trem', C['s4'], m + 24, no - C['s4'], .4)
    sting(c, no, .42, 1.0, (38, 39, 51, 56, 63)); c.n('xylo', no, 87, .2, .8); c.n('xylo', no + .06, 86, .2, .7); c.done(-14)
    k = 3.5 / DU['s5']; c = Cue(C['s5'], s('s5', 3.08 / k), .26, 1.8, fade=.02)                                     # three breaths, each one higher
    for i, (a, b, ch) in enumerate(((.10, .84, (50, 57, 62, 65)), (1.00, 1.90, (51, 58, 63, 67, 70)), (2.05, 3.08, (53, 60, 65, 69, 74, 77)))):
        a, b = s('s5', a / k), s('s5', b / k)
        for m in ch: c.n('vln_trem' if m >= 62 else 'vc_trem', a, m, b - a, .6 + .15 * i)
        for m in ch[1:4]: c.n('hrn_sus' if m <= 60 else 'tpt_sus', a + .1, m, b - a - .1, .35 + .2 * i, att=.12)
        rl = soxr.resample(orch.hit('timp_roll', k=i), orch.SR, SR)[:int((b - a) * SR)]; c.put(rl * np.linspace(.05, .35 + .2 * i, len(rl))[:, None], a); cy = soxr.resample(orch.hit('susp', k=i), orch.SR, SR); w = int((b - a) * SR); cy = cy[max(0, np.argmax(np.abs(cy).max(1)) - w):][:w]; c.put(cy * np.linspace(.1, .3 + .2 * i, len(cy))[:, None], a)
    for q in ('vln_trem', 'vc_trem'): c.expr(q, [(s('s5', x / k), v) for x, v in ((.0, .15), (.10, .2), (.84, .6), (1.0, .25), (1.90, .8), (2.05, .3), (3.08, 1.25))])
    c.done(-13.5)
    t = s('s6', .065); c = Cue(t - .01, t + .34, .34, 2.0, ring=.5)                                                 # CHOO: everybody at once
    for i, m in (('tpt_stac', 74), ('tpt_stac', 78), ('tpt_stac', 81), ('hrn_stac', 57), ('hrn_stac', 62), ('tbn_stac', 50), ('tbn_stac', 57), ('tuba_sus', 38), ('piano', 26), ('piano', 38)): c.n(i, t, m, .28, 1.0)
    c.hit('crash', t, .8); c.hit('gong', t, .35); c.hit('bass', t, .7); c.hit('timp', t, .7, midi=38); c.done(-12)
    q = .205; t0 = C['s7'] + .02; tc = s('s9', .145); c = Cue(C['s7'] - .02, tc, .28, 1.7, fade=.015)               # Jingle Bells, the whole orchestra, cut off by the crash
    mel = ((0, 78, 1), (1, 78, 1), (2, 78, 2), (4, 78, 1), (5, 78, 1), (6, 78, 2), (8, 78, 1), (9, 81, 1), (10, 74, 1.5), (11.5, 76, .5), (12, 78, 2))
    for u, m, d in mel:
        t = t0 + u * q
        if t > tc - .03: continue
        c.n('tpt_stac' if d <= 1 else 'tpt_sus', t, m, d * q * .9, .95, att=.004, rel=.05); c.n('vln_sus', t, m + 12 if m < 80 else m, d * q * .95, .8, legato=True, att=.02); c.n('vln_sus', t, m, d * q * .95, .8, legato=True, att=.02); c.n('glock', t, m + 12, .3, .75); c.n('hrn_sus', t, m - 12 if m - 12 <= 60 else m - 24, d * q * .9, .7, att=.01); c.n('fl_sus', t, m + 12, d * q * .9, .6, att=.01); c.n('xylo', t, m + 12, .2, .5)
    for u in range(12):
        t = t0 + u * q; ch = (62, 66, 69) if u < 8 or u >= 10 else (59, 62, 66)
        if u % 2 == 0: m = (38, 45)[(u // 2) % 2]; c.n('tuba_sus', t, m, .13, .9, att=.004, rel=.05); c.n('cb_sus', t, m, .14, .9, att=.006, rel=.05, legato=True); c.n('bsn_stac', t, m + 12, .1, .7); c.hit('timp', t, .28, midi=m)
        else: [c.n('hrn_stac', t, m - 12, .09, .7) for m in ch]; [c.n('vln_pizz', t, m, .09, .7) for m in ch]
        c.hit('snare', t, .12 if u % 2 else .07, k=u); c.hit('tri', t, .06, k=u) if u % 2 == 0 else None
    c.hit('crash', t0, .4, k=1); c.done(-12.5)
    t0 = s('s9', .74); q = .215; c = Cue(C['s9'] + .5, C['ma'], .30, 1.8, fade=.10)                                 # a very sad "We wish you a merry Christmas"
    for u, m, d in ((0, 50, 1), (1, 55, 1), (2, 55, .5), (2.5, 57, .5), (3, 55, .5), (3.5, 54, .5), (4, 52, 1), (5, 52, 1.8)): c.n('vc_sus', t0 + u * q, m, d * q * .95, .55, legato=True, att=.05); c.n('bsn_stac', t0 + u * q, m, .12, .5)
    c.done(-22)
    c = Cue(C['ma'], C['mb'] + .02, .22, 1.3); a = 0                                                                # Mom's steps
    for i in range(1, 5):
        t = i * pi / 12 - (C['ma'] % (pi / 12))
        if .02 < t < .62: stroke(c, C['ma'] + t, a, .8); a += 1
    bw = wd('09', 1); [c.n('vln_pizz', bw - .42 + .14 * i, m, .1, .6) for i, m in enumerate((74, 75, 80))]; [c.n('bsn_stac', bw - .42 + .14 * i, m, .1, .5) for i, m in enumerate((50, 51, 56))]; c.done(-17)
    c = Cue(C['mc'], C['md'], .34, 2.4, fade=.05); t = C['mc']; h = L['11'] - .12; mo = wd('11', 2)                 # something warm: the monster has a mom now
    [c.n('vln_pizz', t + .12 + .20 * i, m, .12, .5) for i, m in enumerate((69, 74, 73))]
    for m in (43, 50, 55, 59): c.n('vc_sus', h, m, mo - h + .06, .45, legato=True, att=.18)
    for m in (62, 66, 71): c.n('vla_sus' if m < 64 else 'vln_sus', h, m, mo - h + .06, .42, legato=True, att=.18)
    for m in (38, 45, 50, 54): c.n('vc_sus', mo, m, C['md'] - mo, .6, legato=True, att=.10)
    for m in (62, 66, 69, 74, 78): c.n('vla_sus' if m < 64 else 'vln_sus', mo, m, C['md'] - mo, .6, legato=True, att=.10)
    [c.n('harp', mo + .055 * i, m, .8, .6) for i, m in enumerate((50, 57, 62, 66, 69, 74, 78, 81))]; [c.n('glock', mo + .30 + .11 * i, m, .5, .5) for i, m in enumerate((86, 90, 93))]; c.done(-18)
    c = Cue(C['md'], C['s10'] + .02, .20, 1.2); t = L['12'] - .06                                                   # "MOM?!"
    for m in (68, 74, 75): c.n('vln_pizz', t, m, .1, .95)
    c.n('xylo', t, 80, .2, .8); c.n('xylo', t + .07, 74, .2, .6); c.n('bsn_stac', t + .28, 50, .1, .6); c.n('bsn_stac', t + .42, 44, .1, .7); c.hit('timp', t, .35, midi=38); c.done(-16)
    c = Cue(C['s10'], C['s11'], .22, 1.3); t = C['s10']                                                             # "Next house!" ... that one?
    for i, m in enumerate((74, 78, 81, 86)): c.n('glock', t + .06 * i, m + 12 if m < 82 else m, .2, .7); c.n('vln_pizz', t + .06 * i, m, .1, .8); c.n('tpt_stac', t + .06 * i, m if m <= 84 else 84, .06, .6)
    for i, (m, x) in enumerate(((50, .48), (51, .66), (56, .84))): c.n('bsn_stac', t + x, m, .12, .8); c.n('vc_sus', t + x, m, .12, .7, att=.006, rel=.1, legato=True); c.n('tuba_sus', t + x, m - 12, .1, .6, att=.004, rel=.05)
    c.done(-16.5)
    c = Cue(C['s11'], END, .22, 1.3, fade=.01); d = DU['s11']; t = C['s11']                                         # tiptoe on the roof, and round again
    for i, m in enumerate((62, 64, 65, 67, 68)): c.n('vln_pizz', t + .10 * i, m, .1, .75); c.n('bsn_stac', t + .10 * i, m - 12, .1, .6)
    for i in range(9): c.n('xylo', t + .57 * d + .038 * i, 69 + 2 * i, .06, .5); c.n('harp', t + .57 * d + .038 * i, 69 + 2 * i, .1, .5)
    c.done(-17)

# ================================================================ mix
SPEECH = {'01': -9.5, '02': -10.5, '03': -11.5, '04': -9.5, '05': -11.0, '06': -11.0, '07': -9.5, '09': -10.0, '10': -11.0, '11': -9.5, '12': -9.0, '13': -11.5}; DUCK = {'01': -6, '02': -4, '03': -4, '04': -5, '05': -5, '06': -3, '07': -5, '09': -5, '10': -4, '11': -4, '12': -4, '13': -5}
def bed():
    def loop(f, g, lo, hi, sp=1.0): x, sr = sf.read(next(d for d in RD if os.path.exists(d + f + '.wav')) + f + '.wav', dtype='float64'); x = x if x.ndim == 1 else x.mean(1); x = soxr.resample(x, sr * sp, SR); x = ss.sosfilt(ss.butter(2, (lo / (SR / 2), hi / (SR / 2)), 'bandpass', output='sos'), x); k = int(.8 * SR); w = np.linspace(0, 1, k); y = x[:-k].copy(); y[:k] = y[:k] * w + x[-k:] * (1 - w); y = np.tile(y, N // len(y) + 2); y = np.stack([y[:N], np.roll(y, 9377)[:N]], 1); return y * db(g) / (np.sqrt((y ** 2).mean()) + 1e-9)
    g = np.ones(N); g[int(C['s2'] * SR):int(C['s3'] * SR)] = 0; g[int((C['s5'] + 3.08 * DU['s5'] / 3.5) * SR):int(C['s6'] * SR)] = 0; g[int(C['s7'] * SR):int(C['s8'] * SR)] = 2.4; g = ss.sosfiltfilt(ss.butter(1, 12 / (SR / 2), output='sos'), g); return (loop('45642', -37, 150, 4000, .85) + loop('390849', -42, 700, 8000)) * g[:, None]
def main():
    effects(); music(); voice, mk = np.zeros((N, 2)), np.zeros(N)
    for k, t in L.items(): x = st2(sf.read(f'{V}/final_{k}.wav', dtype='float64')[0]); n = W[k]['len']; MX.add(voice, x, t, db(SPEECH[k] - MX.talk_level(x[:int(n * SR)]))); i, j = int(t * SR), min(N, int((t + n) * SR)); mk[i:j] = np.minimum(mk[i:j], DUCK[k])
    sm = lambda x, q: ss.sosfiltfilt(ss.butter(1, 1 / (2 * pi * q) / (SR / 2), output='sos'), np.concatenate([x[-SR:], x, x[:SR]]))[SR:-SR]; dm = sm(np.concatenate([mk[int(.05 * SR):], mk[:int(.05 * SR)]]), .03); k5 = DU['s5'] / 3.5; quiet = [(1.90, C['s1'] - .02), (C['s5'] + 3.10 * k5, C['s6'] + .03)]; gate = MX.ramp_gate(N, quiet, fall=.05)
    low = ss.butter(1, 125 / (SR / 2), output='sos'); sfx = HITS * db(dm * .5)[:, None] + bed(); mus = MUS * db(dm)[:, None]; sfx, mus = (x * gate[:, None] for x in (sfx, mus)); sfx, mus = (x - .50 * ss.sosfiltfilt(low, x, axis=0) for x in (sfx, mus)); res = {}
    for name, y in (('mix', sfx + mus + voice), ('mix_nomusic', sfx + voice)): y, lu, tp = MX.master(y, -14.0); sf.write(f'{B}/{name}.wav', y, SR, subtype='PCM_24'); res[name] = y; print(f'{name}.wav {len(y) / SR:.3f} s {lu:.1f} LUFS true peak {tp:.2f} dB, {len(LOG)} sounds')
    pv, po, pm = MX.phone(voice), MX.phone(sfx + mus), MX.phone(sfx + mus + voice)
    for k, t in sorted(L.items(), key=lambda q: q[1]): i, j = int(t * SR), min(N, int(le(k) * SR)); m = 960; a = (pv[i:j][:(j - i) // m * m].reshape(-1, m) ** 2).mean(1); b = (po[i:j][:(j - i) // m * m].reshape(-1, m) ** 2).mean(1); on = a > a.max() * .03; q = 10 * np.log10(a[on].mean() / (b[on].mean() + 1e-12)); print(f'  line {k} {t:6.2f}-{le(k):5.2f}: voice {q:+.0f} dB over the rest on a phone' + ('' if q >= 7 else '   <-- LOOK'))
    for t, name, x, t2 in sorted(LOG, key=lambda q: q[0]):
        i, j = int(t2 * SR), min(N, int((t2 + .5) * SR)); px = MX.phone(np.concatenate([x, np.zeros((SR, 2))]))[:j - i]; m = 2400; e = np.convolve(px ** 2, np.ones(m) / m, 'same'); p = int(np.argmax(e)); rest = pm[i:j][:len(px)] - px * gate[i:j][:len(px)]; q = 10 * np.log10(e[p] / (np.convolve(rest ** 2, np.ones(m) / m, 'same')[p] + 1e-12))
        if q < -9 or 'all' in sys.argv: print(f'  sound {t:6.2f} {name:24s} {q:+4.0f} dB against the rest' + ('   (hidden)' if q < -9 else ''))
    y = res['mix'].mean(1); n = 24000; print('  loudness every half second:', ' '.join(f'{10 * np.log10((pm[i:i + n] ** 2).mean() + 1e-12):.0f}' for i in range(0, N - n, n))); z = np.concatenate([y[-4800:], y[:4800]]); d = np.abs(np.diff(z)); print(f'  loop point: step {d[4799]:.4f} (normal steps there {np.percentile(d[4300:5300], 95):.4f})')
if __name__ == '__main__': main()
