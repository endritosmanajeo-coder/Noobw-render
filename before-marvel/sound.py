# sound.py - 27 Dec 2026: the complete sound of the film "who copied who": voice, our own music, all effects, mix. 48 kHz stereo, exactly as long as the picture.
#   python3 sound.py mus [A B C ..]   music, one part per hero (snd/mus_A.npy ..)       A web, B iron, C thunder, D panther, E doom, F shrinking, G names, H wonder, I march, J alone, K who copied who
#   python3 sound.py fx               all effects (snd/fx.npy)
#   python3 sound.py mix              voice + music + effects -> mix.wav, and the numbers (loudness, peak, voice against the rest for every phrase)
#   MOVE A HIT: change its second in HIT (film seconds), then: python3 sound.py fx mix.      MOVE A LINE OF THE VOICE: change it in cut.py, then: python3 sound.py mix
#   Recordings: CC0 only (list: p41/snd/cc0.json, files p41/snd/raw/ID.wav). Orchestra: VSCO 2 CE (CC0). Organ: CC0 recording of one real pipe, built into a full organ here. Everything else is computed.
import sys, os, json, math, time, gc
for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ.setdefault(_k, '1')
sys.dont_write_bytecode = True
P = '/home/claude/p44'; sys.path.insert(0, P); sys.path.append('/home/claude/noobw-render/blender')
import numpy as np, soundfile as sf, scipy.signal as ss, soxr
import orch, soundkit as S, cut
from soundkit import T, st, mono, pk, rng, filt, bell, fade, env, sat, curve, wander, lay, pan, sweep_pan, bend, modal, burst, thud, air, band, stick, bubbles, strands, wet, db
from numpy import pi
SR = 48000; N = cut.TOTAL * SR // 24; DUR = N / SR; RAW = '/home/claude/p41/snd/raw/'; O = P + '/snd/'; A_ = cut.A

# ================================================================ 1. WHEN THINGS HAPPEN (film seconds; measured on the finished pictures: a big letter lands .13 s after it appears)
HIT = dict(punch=0.0, shot=.72, splat=.81, yank=2.12, land=3.08, rise=3.30, p02=5.0, oldweb=5.21, stamp1=5.49, page2=5.665, page3=6.205, count0=6.30, count1=6.82, plus21=6.94, tunnel=7.0,
           foot=9.09, whip=9.30, eyes1=9.75, p04=10.25, cents=10.51, page4=10.67, iron=10.865, y63=11.36, hatch=11.70, lift=12.25, shut=13.58, eyes2=13.83, fist=14.10, lens=14.54,
           bolt1=15.0, bolt2=15.87, p05=16.42, thor1=16.64, thor2=16.75, y62=16.965, wind=17.17, throw=17.59, blast=18.04, back=18.55, catch=19.007,
           glow=19.65, leap=19.98, slow0=20.30, rip=21.415, p06=21.75, pan1=22.04, pan2=22.50, ink=23.73,
           flash1=25.17, flash2=25.37, lamp1=25.20, lamp2=25.59, doom=26.49, name=26.68, y62b=27.63, arcs=28.22, bolt3=28.53, bolt4=29.53,
           ray=30.76, zip1=30.84, zip2=31.16, zip3=31.48, rayoff=31.78, glass=32.04, clink=32.337, stop=35.40,
           jan=36.13, wanda=36.83, split=38.083, small=38.30, wasp=39.22, witch=39.89, p10=41.208, notm=42.60, fly=43.05, dark0=44.33, dark1=45.95, flick=46.13,
           p11=46.542, who1=47.142, copied=47.462, who2=47.882, thread=48.862)

# ================================================================ 2. SMALL TOOLS
def R(i, a=0.0, b=None, sp=1.0, lo=60, hi=None, fi=.002, fo=.03, two=False):
    """seconds a..b of a real recording. sp < 1 = slower and deeper (small things become giants)"""
    with sf.SoundFile(f'{RAW}{i}.wav') as f:
        sr = f.samplerate; f.seek(int(max(0, a) * sr)); x = f.read(int(((len(f) / sr if b is None else b) - max(0, a)) * sr), dtype='float32', always_2d=True)
    x = x if two and x.shape[1] == 2 else x.mean(1); y = soxr.resample(x, sr * sp, SR, quality='HQ').astype(np.float64); z = np.zeros((900,) + y.shape[1:]); return pk(fade(filt(np.concatenate([z, y]), lo, hi)[900:], fi, fo))
def on(x, th=.35): e = np.abs(mono(x)); return int(np.argmax(e > th * e.max())) / SR                                # where a sound really begins
def put(bus, t, x, g=0.0, p=None, at=0.0):
    """lay x into the film: its second `at` falls on film second t, g in dB, p = left/right. What sticks out at the end goes on at the beginning (the film is a loop)"""
    x = (st(np.asarray(x)) if p is None else pan(np.asarray(x), p)) * db(g); n = len(bus); i = int(round((t - at) * SR)); k = 0
    while k < len(x): j = (i + k) % n; m = min(len(x) - k, n - j); bus[j:j + m] += x[k:k + m]; k += m
def kw(x):
    """what the ear weighs (K filter of the loudness meter)"""
    return ss.lfilter([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621], ss.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585], x, axis=0), axis=0)
def level(x, pct=80):
    """how loud the louder parts are (dB, about LUFS)"""
    y = kw(st(x)); h = int(.1 * SR); k = len(y) // h
    if k < 1: return -99.
    e = (y[:k * h] ** 2).sum(1).reshape(k, h).mean(1); e = np.convolve(e, np.ones(min(4, k)) / min(4, k), 'same'); return float(-.691 + 10 * np.log10(np.percentile(e, pct) + 1e-12))

# ================================================================ 3. THE MUSIC. Our theme has five notes: 1 4 5 b3' 2'  (D G A, up to F, down to E: it never comes home, it asks a question)
TH, TH_MAJ, TH_EVIL = (0, 5, 7, 15, 14), (0, 5, 7, 16, 14), (0, 6, 7, 15, 13)
for _i, _d in dict(tpt_sus=8, tpt_stac=5, hrn_sus=4, hrn_stac=3, tbn_sus=2, tbn_stac=2, tuba_sus=-1, vln_sus=6, vln_trem=3, vla_sus=-1, vc_sus=-3, cb_sus=2, glock=6, fl_sus=4, harp=5, vln_pizz=1, bsn_stac=4, cl_stac=4).items(): orch.LEVEL[_i] *= 10 ** (_d / 20)      # the tune in front: trumpets and horns up, cellos back
_AT = {}
def attack(inst, m, v, rr=0):
    """how late the recorded note speaks (s), so that every note can start early and arrive on time"""
    r = orch.pick(inst, m, v, rr); f = r['file']
    if f not in _AT: x = np.abs(orch._load(f)[:int(1.0 * orch.SR)]).max(1); h = 220; k = len(x) // h; e = x[:k * h].reshape(k, h).max(1); _AT[f] = float(np.argmax(e > .45 * e.max())) * h / orch.SR
    return _AT[f] / 2 ** ((m - r['midi']) / 12)
class Cue:
    """one piece of music from film second a to b (ring = how long it may sound on)"""
    PRE = .4
    def __init__(c, a, b, seed=1, ring=2.2): c.a, c.b, c.d = a - c.PRE, b, b - a + c.PRE + ring; c.S = orch.Score(c.d, seed); c.x = np.zeros((int(c.d * SR) + 8, 2)); c.rr = {}; c.sc = {}
    def n(c, inst, t, m, d, v, att=None, rel=None, **k):
        for q in (m if isinstance(m, (tuple, list)) else (m,)): a = min(.22, attack(inst, q, v)); c.S.note(inst, max(0, t - c.a - max(0, a - .012)), q, max(.04, d + a), v, att=att, rel=rel, human=.0015, **k)
    def sp(c, inst, t, m, v, d=.045, rel=.05):
        """a short bouncing bow stroke"""
        for q in (m if isinstance(m, (tuple, list)) else (m,)):
            k = (inst, q); c.rr[k] = c.rr.get(k, -1) + 1; r = c.rr[k] % 2; key = (inst, q, round(v * 8), r, d)
            if key not in c.sc: a = attack(inst, q, v, r); y = orch.note_audio(inst, q, d, round(v * 8) / 8, .003, rel, r, skip=max(0, a - .006), seed=3 + r); u = np.arange(len(y)) / orch.SR; c.sc[key] = y * (4.2 * (.14 + .86 * np.exp(-u / .034)))[:, None].astype(np.float32)
            y = c.sc[key]; b = c.S.bus.setdefault(inst, np.zeros((c.S.n, 2), np.float32)); i = max(0, int((t - c.a) * orch.SR)); n_ = min(len(y), c.S.n - i)
            if n_ > 0: b[i:i + n_] += y[:n_]
    def put(c, t, y, g=0.0, p=None, at=0.0):
        y = (st(y) if p is None else pan(y, p)) * db(g); i = int((t - at - c.a) * SR); y = y[-i:] if i < 0 else y; i = max(0, i); m = min(len(y), len(c.x) - i)
        if m > 0: c.x[i:i + m] += y[:m]
    def drum(c, name, t, g=0.0, **k): y = soxr.resample(orch.hit(name, **k), orch.SR, SR); c.put(t, y, g, at=min(.06, on(y, .3)))
    def war(c, t, v=1.0, k=0, p=0.0): y = war(v, k); c.put(t, y, 20 * math.log10(max(.05, v)) - 3, p, at=.002)
    def swell(c, te, d, g=0.0, k=1):
        """a cymbal that grows into te"""
        y = soxr.resample(orch.hit('susp', k=k), orch.SR, SR); q = (3.84, 4.57)[k - 1]; y = y[int((q - d) * SR):int(q * SR)]; c.put(te, fade(pk(y), .15, .03), g, at=len(y) / SR)
    def roll(c, a, b, m, g0, g1, k=2):
        y = soxr.resample(orch.hit('timp_roll', k=k, speed=440 * 2 ** ((m - 69) / 12) / (95, 128, 146, 170, 295)[k]), orch.SR, SR); y = y[:int((b - a) * SR)]; u = np.linspace(0, 1, len(y))[:, None]; c.put(a, fade(pk(y) * db(g0 + (g1 - g0) * u), .05, .04))
    def done(c, lv, stops=(), verb=.26, secs=2.0, bright=1.15, drums=0.0, low=70):
        """render, glue, set the loudness, silence where silence is wanted: stops = [(from, to, fade)]"""
        y = c.S.render(verb=verb, verb_secs=secs, bright=bright, comp=False); y = soxr.resample(y, orch.SR, SR).astype(np.float64); n_ = min(len(y), len(c.x)); y = y[:n_]; ld = level(y); y = y * db(-20 - ld) if ld > -70 else y; y = y + filt(c.x[:n_], 38) * db(drums - 8)
        y = bell(filt(y, low, None), 320, -1.5, .8); y = bell(y, 2600, 2.0, .7); t = np.arange(n_) / SR + c.a; g = np.ones(n_)
        for a, b, f in stops: g *= 1 - np.clip((t - a) / f, 0, 1) * np.clip((b - t) / .01, 0, 1)
        y = y * g[:, None]; i0, i1 = int(c.PRE * SR), int((c.b - c.a) * SR); y = y * db(lv - level(y[i0:i1])); return y, c.a
_WAR = {}
def war(v, k=0):
    """war drum: a skin as big as a table. The knock of the stick is what a phone can play"""
    q = (round(v * 4), k % 4)
    if q in _WAR: return _WAR[q]
    r = rng(40 + k); s = 1 + .06 * ((k % 4) - 1.5); b = soxr.resample(orch.hit('bass', k=(4, 5, 7, 8)[k % 4]), orch.SR, SR)[:int(1.4 * SR)]; b = np.roll(b, -int(on(b, .3) * SR), 0); skin = modal(burst(3.5, r, 90, 5000), [(118 * s, .34, 1.), (187 * s, .22, .9), (262 * s, .17, .8), (351 * s, .13, .7), (498 * s, .09, .5), (742 * s, .06, .35)], .5); tick = pk(filt(r.normal(0, 1, 900) * np.exp(-np.arange(900) / 90), 1500, 8000, 1))
    y = lay(1.4, (st(sat(thud(62 * s, 95, .17, .9, .002, 34), 1.6)), 0, .55), (pk(b), 0, .55), (st(sat(pk(skin), 1.8)), .001, .60), (st(tick), 0, .10 + .22 * v)); _WAR[q] = pk(fade(y, .0005, .3)); return _WAR[q]
_ORG = {}
def pipe(m):
    """one real organ pipe (CC0 recording), moved to note m"""
    if m not in _ORG:
        x, sr = sf.read(f'{RAW}205570.wav', dtype='float32'); x = x.mean(1) if x.ndim > 1 else x; x = x[int(.86 * sr):int(6.4 * sr)]; y = soxr.resample(x, sr * 440 * 2 ** ((m - 69) / 12) / 261.5, SR).astype(np.float64); _ORG[m] = pk(filt(y, 40, None))
    return _ORG[m]
def organ(m, d, v=1.0, bright=1.0, trem=0.0):
    """a full organ: five rows of pipes (16', 8', 4', 2 2/3', 2') for one key"""
    n_ = int((d + .12) * SR); z = np.zeros((n_, 2)); r = rng(m)
    for o, g, p in ((-12, .5, 0), (0, 1., -.3), (12, .62 * bright, .35), (19, .30 * bright, -.5), (24, .34 * bright, .5)):
        y = pipe(m + o); y = y if len(y) >= n_ else np.concatenate([y[:-4800]] + [y[9600:]] * 6)[:n_ + 9600]; j = int(r.integers(0, 400)); y = y[j:j + n_]; y = np.pad(y, (0, n_ - len(y))); z += pan(y, p) * g
    t = np.arange(n_) / SR; z *= (np.clip((d + .10 - t) / .10, 0, 1) * (1 + trem * np.sin(2 * pi * 6.1 * t)))[:, None]; return z * .3 * v
def tutti(c, t, root, d, v=1.0, third=3, top=True, crash=True):
    """everybody: a chord on root (a low D is 38)"""
    lo = root; c.n('cb_sus', t, lo, d, v); c.n('vc_sus', t, (lo + 12, lo + 19), d, v); c.n('tuba_sus', t, lo if lo >= 34 else lo + 12, d, .9 * v); c.n('tbn_sus', t, (lo + 12, lo + 19), d, v); c.n('tbn_stac', t, (lo + 12, lo + 19), .3, v); c.n('hrn_stac', t, (lo + 19, lo + 24, lo + 24 + third), .35, v); c.n('hrn_sus', t, (lo + 12, lo + 19), d, .9 * v); c.n('vln_trem', t, (lo + 36, lo + 36 + third), d, .8 * v); c.n('vla_sus', t, (lo + 24, lo + 31), d, .9 * v)
    if top: c.n('tpt_stac', t, (lo + 24, lo + 24 + third, lo + 31), .3, v); c.n('tpt_sus', t, (lo + 24 + third, lo + 31), d, .8 * v); c.n('vln_sus', t, (lo + 36 + third, lo + 43), d, .9 * v)
    c.drum('timp', t, 0, midi=lo if lo > 40 else lo + 12, vel=v); c.war(t, v, 0); c.war(t + .012, .8 * v, 1, .3)
    if crash: c.drum('crash', t, -7, k=1, secs=min(3.0, d + 1.6), vel=v)
def theme(c, root, ts, end, v=.9, th=TH, voices=('tpt', 'hrn', 'tbn'), sus=True):
    """the five notes: ts = their five moments, end = when the last one stops"""
    for j, (t, s) in enumerate(zip(ts, th)):
        e = ts[j + 1] if j < 4 else end; d = max(.07, e - t - .02); long = d > .24 and sus; w = v * (1.0 if j > 2 else .88)
        if 'tpt' in voices: c.n('tpt_stac', t, root + 12 + s, .2, w); (c.n('tpt_sus', t, root + 12 + s, d, w, rel=.12) if long else 0)
        if 'hrn' in voices: c.n('hrn_stac', t, root + s, .2, w); (c.n('hrn_sus', t, root + s, d, w, rel=.14) if long and root + s <= 65 else 0)
        if 'tbn' in voices: c.n('tbn_stac', t, root + s - (12 if root + s > 66 else 0), .2, w); (c.n('tbn_sus', t, root + s - (12 if root + s > 66 else 0), d, w, rel=.12) if long else 0)
        if 'tuba' in voices: c.n('tuba_sus', t, max(34, root + s - 12), max(.16, d), w, rel=.1); c.n('cb_sus', t, max(31, root + s - 12), max(.16, d), w, rel=.1)
        if 'xyl' in voices: c.n('xylo', t, root + 24 + s, .3, w); c.n('vln_pizz', t, root + 12 + s, .3, w); c.n('vln_pizz', t, root + 24 + s, .3, .8 * w)
        if 'reed' in voices: c.n('bsn_stac', t, root + s, .2, w); c.n('cl_stac', t, root + 12 + s, .2, .9 * w)
B8 = 5 / 48                                                                                      # a sixteenth at 144 beats a minute = 2.5 pictures; the cuts at 2.917, 5.0 and 8.75 fall on beats
MOT = (0, 0, 12, 0, 0, 7, 0, 12, 0, 0, 12, 0, 7, 0, 12, 7)
def motor(c, a, b, root, v0, v1, step=B8, acc=(0, 3, 6, 8, 11, 14), pat=MOT, hi=True, lowb=True, k0=0):
    """the engine of the film: short low bows, never still"""
    k = 0
    while a + k * step < b - .02:
        t = a + k * step; u = (t - a) / max(.01, b - a); q = (k + k0) % 16; r = root(t) if callable(root) else root; v = (v0 + (v1 - v0) * u) * (1.0 if q in acc else .66); m = r + pat[q % len(pat)]; c.sp('vc_sus', t, m, v)
        if hi: c.sp('vla_sus', t, m + 12, .85 * v)
        if lowb and q in acc: c.sp('cb_sus', t, r - 12 if r - 12 >= 30 else r, v, .08, .08)
        k += 1
def m_A():
    """the web: playful and sharp"""
    c = Cue(0, 8.75, 11, 1.2); D = lambda t: 50 if t < 2.9 else 46 if t < 4.16 else 48 if t < 4.99 else 50 if t < 5.82 else 53 if t < 6.65 else 55 if t < 7.07 else 57 if t < 7.49 else 58 if t < 7.90 else 59 if t < 8.32 else 61
    tutti(c, 0, 38, .28, 1.0); motor(c, B8 * 2, 2.917, D, .50, .80); motor(c, 2.917, 5.0, D, .7, .8); motor(c, 5.0, 7.083, D, .7, .85); motor(c, 7.083, 8.60, D, .8, 1.0)
    for k in range(28):                                                                          # plucked answers on the off beats
        t = B8 * (4 * k + 2)
        if t > 8.5: break
        r = D(t); c.n('vln_pizz', t, (r + 24, r + 31), .2, .62); c.n('xylo', t, r + 24 + (12, 7, 19, 12)[k % 4], .2, .5); c.n('bsn_stac', t - 2 * B8, r - 12 + (0, 7)[k % 2], .2, .6)
    for k in range(4, 82):
        if k * B8 < 8.55 and (k % 16) in (0, 3, 6, 10, 12): c.war(k * B8, (.62 if k % 16 else .85) * (.8 + .25 * min(1, k / 80)), k, (-.3, .3, 0, .4, -.4)[k % 5])
        if k * B8 < 8.55 and k % 2 == 0: c.drum('march', k * B8, -19 if k % 4 else -15, k=(4, 3, 2, 3)[k // 2 % 4], secs=.18)
    c.swell(2.917, 1.0, -9); tutti(c, 2.917, 34, .3, .85, 4, crash=False); theme(c, 50, [3.333 + B8 * q for q in (0, 1, 2, 3, 5.5)], 4.30, .95, voices=('tpt', 'xyl', 'hrn')); c.war(3.333 + B8 * 5.5, .9, 2)
    theme(c, 50, [5.0 + B8 * q for q in (0, 1, 2, 3, 4.75)], 5.75, .95, voices=('tpt', 'xyl', 'hrn')); c.war(5.0, .95, 0); c.war(5.495, .9, 1); tutti(c, HIT['plus21'], 43, .22, .9, 3, crash=False)
    for k, m in enumerate((69, 70, 71, 73, 74, 76, 77, 79, 81, 82, 83, 85)): c.n('vln_trem', 7.083 + k * .127, m, .16, .38 + .035 * k); c.n('tpt_stac', 7.083 + k * .127, m - 7, .12, .35 + .045 * k)
    c.swell(8.62, 1.5, -5); c.roll(7.6, 8.62, 45, -16, -4); return c.done(-19, stops=[(8.62, 99, .05)], drums=1)
def m_B():
    """the robot: heavy, slow, mechanical. 120 beats: the foot (9.083), the hatch (13.583) and the lens (14.583) are beats"""
    c = Cue(8.75, 14.667, 12, .8); g0 = 9.083; c.n('cb_sus', 8.76, 36, .3, .5); c.n('vc_trem', 8.76, (48, 49), .32, .6); tutti(c, g0, 36, .55, 1.0, 3, top=False); c.drum('gong', g0, -9, k=3, secs=2.4)
    for k in range(1, 44):                                                                       # the machine: anvil, bass and bassoon in eighths
        t = g0 + k * .125
        if t > 14.42: break
        q = k % 8; lo = t > 13.6; v = (.9 if q == 0 else .72 if q in (3, 4, 6) else .45) * (1 if not lo else .8 + .4 * (t - 13.6)); r = 36 if t < 13.6 else 36 + int((t - 13.6) / .25)
        c.sp('cb_sus', t, r, v, .09, .10); c.sp('vc_sus', t, r + 12, v, .08, .08); (c.n('bsn_stac', t, r + (0 if q != 6 else 3), .2, v) if q in (0, 3, 6) else 0)
        if q in (0, 4): c.war(t, .95 if q == 0 else .7, k); c.drum('timp', t, -5, midi=48 if q == 0 else 43, vel=.8)
        if q in (2, 6, 7): c.put(t, R(386111, 0, .5, .74 if q == 2 else .82, 300, 9000, .0005, .25), -20 if q != 2 else -16, .4 if q == 2 else -.3)
    theme(c, 48, [9.583, 9.833, 10.083, 10.333, 10.850], 11.30, 1.0, voices=('hrn', 'tbn', 'tuba')); c.war(10.51, .9, 1); c.war(10.862, 1.0, 0); c.n('tpt_stac', 10.862, (62, 67), .2, .8); c.n('tbn_stac', HIT['y63'], (43, 50), .2, .9); c.war(HIT['y63'], .8, 2)
    theme(c, 48, [12.083, 12.583, 12.833, 13.083, 13.583], 14.40, .85, voices=('hrn', 'tbn', 'tuba')); tutti(c, 13.583, 36, .5, 1.0, 3); c.n('vln_trem', 13.6, (74, 75), .92, .7); c.n('vla_sus', 13.6, (62, 67), .9, .7); c.roll(13.62, 14.54, 48, -14, -2, 1); c.swell(14.54, .9, -6)
    return c.done(-19, stops=[(14.55, 99, .05)], drums=2)
def m_C():
    """thunder: the theme in major, wide open. 150 beats from the first bolt: 15.0 bolt, 16.4 page, 17.6 throw, 18.0 mountain, 19.0 catch"""
    c = Cue(14.667, 19.5, 13, .6); c.roll(14.70, 15.0, 41, -14, -5, 1); tutti(c, 15.0, 41, .55, 1.0, 4); c.n('vln_trem', 15.05, (77, 81, 84), 1.4, .7); c.n('vc_trem', 15.05, (41, 48), 1.4, .7)
    theme(c, 53, [15.6, 15.8, 16.0, 16.2, 16.64], 17.12, 1.0, TH_MAJ); c.n('tuba_sus', 15.6, 41, .55, .8); c.n('cb_sus', 15.6, 41, .55, .8); c.war(15.6, .9, 0); c.war(16.0, .8, 1); c.war(16.2, .95, 2); c.drum('timp', 16.2, -2, midi=41); c.n('tuba_sus', 16.2, 41, .4, .9); c.n('vc_sus', 16.2, (53, 60), .4, .9)
    tutti(c, 16.64, 39, .42, .95, 4, crash=False); c.war(16.75, .7, 1); c.war(16.965, .9, 2); c.n('tbn_stac', 16.965, (51, 58), .2, .9)
    for k, m in enumerate((65, 67, 69, 70, 72, 74, 76, 77)): c.sp('vln_sus', 17.19 + k * .05, m, .6 + .05 * k, .05); c.sp('vla_sus', 17.19 + k * .05, m - 12, .6 + .05 * k, .05); c.drum('snare', 17.19 + k * .05, -20 + 1.2 * k, k=5, secs=.12)
    c.n('vln_trem', 17.60, (84, 85), .42, .55); tutti(c, 18.04, 37, .5, 1.0, 4); c.war(18.05, 1.0, 3); c.n('vln_trem', 18.5, (79, 82), .5, .8); c.n('hrn_sus', 18.45, (51, 55, 58), .52, .8); c.n('tpt_sus', 18.6, (67, 70, 75), .38, .8); c.n('vc_trem', 18.45, (39, 46), .52, .9); c.roll(18.4, 19.0, 39, -12, -2, 1); c.swell(19.0, .8, -7)
    tutti(c, 19.007, 41, .46, 1.0, 4); c.n('tpt_stac', 19.007, (77, 81), .2, .9); c.n('tpt_sus', 19.007, 81, .44, .9); return c.done(-18, stops=[(19.44, 99, .06)], drums=2)
def m_D():
    """the panther: sneaks, then strikes; its last note IS the strike. Then almost nothing"""
    c = Cue(19.5, 24.75, 14, .6); c.n('vc_trem', 19.52, (40, 47), .9, .32); c.n('cb_sus', 19.55, 40, 1.0, .3); c.n('harp', HIT['glow'], (76, 83), .6, .4); c.n('vln_trem', 20.0, (83, 84), 1.36, .34)
    for k, t in enumerate((20.50, 20.72, 20.94, 21.16)): m = 52 + TH[k]; c.n('bsn_stac', t, m, .2, .55 + .08 * k); c.n('cl_stac', t, m + 12, .2, .5 + .08 * k); c.n('vln_pizz', t, m + 12, .2, .6 + .08 * k); c.sp('vc_sus', t, m - 12, .5 + .1 * k)
    c.n('hrn_sus', 21.16, 55, .24, .5); q = HIT['rip']; tutti(c, q, 40, .20, 1.0, 3); c.n('tpt_stac', q, (78, 71), .16, 1.0); c.n('hrn_stac', q, 66, .16, 1.0); c.n('vln_sus', q, 78, .18, 1.0); c.war(q + .06, .8, 1); c.war(q + .12, .9, 2)
    for k in range(8): t = 21.96 + k * .22; c.sp('vc_sus', t, (40, 40, 47, 40, 45, 40, 43, 40)[k], .42, .10, .12); (c.n('vln_pizz', t, (64, 71, 67, 66)[k // 2], .2, .4) if k % 2 == 0 else 0)
    c.war(HIT['pan1'], .8, 0); c.war(HIT['pan2'], .55, 1); c.n('vln_trem', 22.0, (71, 76), 1.70, .32); c.n('vc_sus', 22.3, 52, 1.4, .34); c.n('vln_sus', 23.80, 83, .60, .14, att=.25, rel=.5); return c.done(-24.5, stops=[(21.72, 21.74, .02)], verb=.30, secs=2.2, drums=1)
def m_E():
    """doom: the same theme, poisoned (1 b5 5 b3' b2'), on a mad organ"""
    c = Cue(24.75, 30.417, 15, .5); c.n('cb_sus', 25.17, 36, 1.25, .22, att=.3); c.n('vln_trem', 25.2, (83, 84), 1.2, .10, att=.4); c.n('piano', HIT['lamp2'], (24, 25), 1.0, .42); c.n('vc_trem', 25.85, (36, 37, 42), .60, .5, att=.35); c.roll(25.75, 26.47, 36 + 12, -24, -6, 1); q = HIT['doom']
    tutti(c, q, 36, .60, 1.0, 3); c.drum('gong', q, -6, k=9, secs=2.6); oz = []
    def org(t, ms, d, v=1.0, br=1.0): [oz.append((t, organ(m, d, v, br))) for m in ms]
    org(q, (36, 48, 55, 60, 63), .19, 1.0); ts = [q, HIT['name'], 26.86, 27.02, HIT['y62b']]; ends = ts[1:] + [28.16]
    for t, e, s in zip(ts, ends, TH_EVIL): org(t, (60 + s, 48 + s), e - t - .02, 1.15); org(t, (36, 43, 51) if s != 13 else (37, 44, 49), e - t - .02, .55, .7)
    theme(c, 48, ts, 28.10, .95, TH_EVIL, ('hrn', 'tbn', 'tuba')); c.war(HIT['name'], 1.0, 0); c.war(HIT['y62b'], .9, 1); st_ = .1185
    for k in range(18):                                                                          # his hands run over the keys while the lightning jumps
        t = 28.22 + k * st_
        if t > 30.40: break
        if t < 29.36: m = 60 + (0, 3, 6, 9, 12, 15, 18, 21, 18, 15)[k % 10]; org(t, (m, m - 12), st_ * .9, .62)
        c.sp('cb_sus', t, 36, .7, .08, .08); c.sp('vc_sus', t, 48 + (0, 0, 1, 0, 6, 0, 3, 1)[k % 8], .7); (c.war(t, .75, k) if k % 4 == 0 else 0)
    ts = [29.40, 29.545, 29.70, 29.86, 30.16]
    for t, e, s in zip(ts, ts[1:] + [30.40], TH_EVIL): org(t, (60 + s, 72 + s, 48 + s), e - t - .015, 1.2); org(t, (36, 42), e - t - .015, .6, .6)
    theme(c, 48, ts, 30.38, 1.0, TH_EVIL, ('hrn', 'tbn', 'tuba', 'tpt')); tutti(c, 29.545, 36, .3, .9, 3, crash=False); c.swell(30.40, .8, -9)
    for t, y in oz: c.put(t, wet(y, 'cloud', .16, 1.0, .9), -2.0, at=.012)
    return c.done(-18.5, stops=[(30.40, 99, .04)], drums=3, secs=2.6, verb=.32)
def m_F():
    """they get smaller and smaller; then under the glass almost no music, only fear; then nothing"""
    c = Cue(30.417, 35.42, 16, .3)
    for k in range(9): t = 30.50 + k * .16; r = 60 - (0 if t < 30.83 else 2 if t < 31.15 else 4 if t < 31.47 else 6); c.n('vln_pizz', t, (r + 12, r + 18), .2, .55); c.n('xylo', t, r + 12 + (0, 6)[k % 2], .2, .45); c.n('bsn_stac', t, r - 12 - (0, 6)[k % 2], .2, .55); c.sp('vc_sus', t, r - 12, .5)
    c.n('vln_trem', 30.45, (78, 79), 1.5, .32); c.n('vc_trem', 31.7, (43, 49), .62, .6, att=.2); c.n('vln_trem', 31.8, (72, 78, 81), .53, .6, att=.2); c.swell(32.335, .5, -10)
    c.n('cb_sus', 32.9, 31, 2.5, .26, att=.6); c.n('vc_trem', 32.9, (43, 44), 2.45, .22, att=.5); c.n('vln_trem', 33.2, (84, 85), 2.2, .16, att=.6)
    for k in range(14): t = 34.0 + k * .10; c.n('vln_trem', t, (66 + k, 67 + k), .13, .22 + .045 * k, att=.03); c.n('vc_trem', t, (49 + k, 50 + k), .13, .20 + .04 * k, att=.03)
    c.S.expr('vln_trem', [(0, 1), (32.33 - c.a, 1), (32.36 - c.a, .0), (32.9 - c.a, 1), (34.0 - c.a, 1.1), (35.4 - c.a, 1.7)]); c.S.expr('vc_trem', [(0, 1), (32.33 - c.a, 1), (32.36 - c.a, 0), (32.9 - c.a, 1), (35.4 - c.a, 1.7)])
    c.roll(34.5, 35.39, 43, -24, -7, 1); return c.done(-24, stops=[(32.36, 32.80, .06), (35.39, 99, .012)], verb=.22, secs=1.6)
def m_G():
    """two names"""
    c = Cue(36.0, 38.083, 17, 1.0); tutti(c, HIT['jan'], 38, .22, .95, 3, crash=False); c.drum('crash', HIT['jan'], -10, k=0, secs=.5); c.n('vln_trem', HIT['jan'] + .02, (74, 81), .60, .55); c.war(HIT['wanda'] - .14, .55, 1); c.war(HIT['wanda'] - .07, .7, 2); tutti(c, HIT['wanda'], 34, .55, 1.0, 4); c.drum('gong', HIT['wanda'], -9, k=3, secs=1.8); c.war(HIT['wanda'] + .02, 1.0, 3)
    c.n('hrn_sus', 36.86, (46, 53, 58), 1.15, .75); c.n('vln_trem', 36.86, (74, 77, 82), 1.15, .65); c.n('vc_sus', 36.86, (46, 53), 1.15, .7); c.S.expr('hrn_sus', [(0, 1), (37.2 - c.a, .6), (38.05 - c.a, 1.2)]); c.swell(38.08, 1.0, -9); return c.done(-19, stops=[(38.12, 99, .25)], drums=3)
def m_H():
    """wonder: three wide chords and the theme as a music box"""
    c = Cue(38.083, 41.208, 18, 1.0)
    def pad(t, lo, ms, d, v): c.n('cb_sus', t, lo, d, v, att=.05); c.n('vc_sus', t, lo + 12, d, v, att=.05); c.n('vla_sus', t, ms[:2], d, v, att=.05); c.n('vln_sus', t, ms[2:], d, v, att=.05); c.n('hrn_sus', t, (lo + 12, ms[0]), d, .7 * v, att=.05)
    pad(38.09, 34, (58, 62, 69, 72, 77), 1.12, .55); [c.n('harp', 38.10 + k * .035, m, 1.0, .5 + .02 * k) for k, m in enumerate((46, 53, 58, 62, 65, 69, 72, 74, 77, 81, 84, 86))]; c.war(HIT['small'], .7, 1)
    pad(HIT['wasp'], 36, (55, 62, 67, 71, 76), .66, .65); c.n('glock', HIT['wasp'], (79, 91), .8, .6); [c.n('harp', HIT['wasp'] + k * .03, m, 1.0, .6) for k, m in enumerate((60, 67, 71, 74, 79, 83))]; c.war(HIT['wasp'], .8, 0); c.n('tpt_sus', HIT['wasp'], (67, 71), .5, .4)
    pad(HIT['witch'], 38, (57, 62, 66, 69, 76), 1.32, .75); c.n('glock', HIT['witch'], (81, 86), .8, .7); [c.n('harp', HIT['witch'] + k * .03, m, 1.2, .65) for k, m in enumerate((62, 66, 69, 74, 76, 78, 81, 86))]; c.war(HIT['witch'], .95, 0); c.drum('crash', HIT['witch'], -13, k=0, secs=2.0); c.n('tpt_sus', HIT['witch'], (66, 69, 74), 1.0, .5); c.drum('timp', HIT['witch'], -3, midi=38 + 12)
    for t, s in zip((40.46, 40.58, 40.70, 40.82, 41.02), TH_MAJ): c.n('glock', t, 74 + s, .6, .8); c.n('harp', t, 74 + s, .6, .7); c.n('fl_sus', t, 74 + s, .16 if s != 14 else .3, .6)
    c.S.expr('vln_sus', [(0, 1), (40.4 - c.a, .8), (41.2 - c.a, 1.35)]); c.swell(41.205, .7, -11); c.roll(40.7, 41.2, 45, -16, -5, 1); return c.done(-20.5, stops=[(41.24, 99, .3)], verb=.36, secs=2.8, drums=1)
def m_I():
    """all heroes stand up: the whole theme, the whole orchestra. 129.6 beats: the stamp (42.597) is beat 4"""
    c = Cue(41.208, 44.33, 19, 1.0); b = .46296; g0 = 41.208; motor(c, g0, 42.58, 50, .8, .95, b / 4); tutti(c, g0, 38, .22, .95, 3); theme(c, 50, [g0, g0 + b / 2, g0 + b, g0 + 1.5 * b, g0 + 3 * b], g0 + 4.0 * b, 1.0, voices=('tpt', 'hrn', 'tbn')); tutti(c, HIT['notm'], 45, .5, 1.0, 4, top=False)
    for k in range(27):
        t = g0 + k * b / 4
        if t < 44.0: (c.war(t, (.95 if k % 4 == 0 else .7) * (1 if t < 43 else .75), k, (-.3, .3, 0)[k % 3]) if k % 8 in (0, 3, 4, 6) else 0); c.drum('snare', t, -17 if k % 4 else -12, k=(5, 1, 3, 2)[k % 4], secs=.16)
    motor(c, HIT['notm'] + b / 4, 44.0, lambda t: 46 if t < 43.52 else 48, .75, .5, b / 4); c.n('hrn_sus', 42.62, (57, 52, 60), .40, .8)
    for t, s in zip((43.06, 43.29, 43.52, 43.75, 44.10), (0, 5, 7, 15, 14)): d = .22 if s != 14 else .32; c.n('hrn_stac', t, 50 + s, .2, .7); c.n('vln_sus', t, 74 + s - 12, d, .7); c.n('vla_sus', t, 62 + s - 12, d, .7)
    c.n('vc_sus', 43.06, (46, 53), .45, .7); c.n('vc_sus', 43.52, (48, 55), .55, .6); c.n('tuba_sus', 43.06, 34, .44, .6); c.n('tuba_sus', 43.52, 36, .5, .55); return c.done(-18, stops=[(44.36, 99, .35)], drums=2)
def m_J():
    """nobody knows: the theme alone, slow and warm, while the lights go out"""
    c = Cue(44.30, 46.542, 20, .5); c.n('harp', 44.34, (46, 53, 57, 62), 1.2, .55); c.n('piano', 44.34, (46, 53, 62), 1.2, .40); c.n('vla_sus', 44.36, (53, 57), 1.0, .30, att=.2); c.n('vc_sus', 44.36, 46, 1.0, .32, att=.2); c.n('harp', 45.40, (43, 50, 58, 62), 1.2, .5); c.n('piano', 45.40, (43, 55, 62), 1.2, .38); c.n('vla_sus', 45.36, (55, 58), 1.0, .28, att=.2); c.n('vc_sus', 45.36, 43, 1.0, .3, att=.2)
    ts = (44.36, 44.68, 45.0, 45.34, 45.86, 46.44)
    for k, s in enumerate(TH): d = ts[k + 1] - ts[k]; c.n('vc_sus', ts[k], 62 + s, d + .05, .62, att=.05, rel=.22); c.n('fl_sus', ts[k], 74 + s, d, .34, att=.05, rel=.2); c.n('piano', ts[k], 74 + s, .8, .42)
    return c.done(-22.5, stops=[(46.40, 99, .12)], verb=.38, secs=2.6)
def m_K():
    """who copied who: only drums and hits, and a question that falls back into the first second of the film"""
    c = Cue(46.542, DUR, 21, .5); q = (HIT['who1'], HIT['copied'], HIT['who2'])
    for k, t in enumerate(np.arange(46.60, 47.10, .0800)): c.war(t, .45 + .08 * k, k, (-.4, .4)[k % 2]); c.sp('vc_sus', t, 50, .5 + .07 * k); c.sp('cb_sus', t, 38, .5 + .07 * k)
    tutti(c, q[0], 38, .20, 1.0, 3); tutti(c, q[1], 41, .26, 1.0, 4, crash=False); tutti(c, q[2], 45, .55, 1.0, 4); c.drum('gong', q[2], -10, k=3, secs=1.4); [c.war(t + .015, 1.0, 3) for t in q]; c.war(47.30, .6, 1); c.war(47.70, .6, 2); c.war(47.78, .75, 1)
    c.n('tpt_sus', q[2], 76, .50, 1.0); c.n('tpt_stac', q[2], (69, 76), .2, 1.0); c.n('vln_sus', q[2], (76, 81), .5, .9)
    for k, t in enumerate((48.44, 48.60, 48.74, 48.86, 48.96, 49.05, 49.13, 49.20, 49.27, 49.33, 49.39)): c.war(t, .5 + .045 * k, k, (-.4, .4)[k % 2]); c.sp('vc_sus', t, 45 + (k > 4) * 1 + (k > 7) * 3, .6 + .035 * k); c.sp('vla_sus', t, 57 + (k > 4) * 1 + (k > 7) * 3, .6 + .035 * k)
    c.n('vln_trem', 48.44, (69, 73), .99, .5, att=.2); c.n('vc_trem', 48.44, (45, 52), .99, .5, att=.2); c.S.expr('vln_trem', [(0, 1), (48.4 - c.a, .5), (49.45 - c.a, 1.6)]); c.swell(DUR - .01, 1.0, -6); c.roll(48.5, DUR - .01, 45, -16, -2, 1); return c.done(-18, stops=[(DUR - .012, 99, .012)], drums=3)
def music(which):
    for w in which: t0 = time.time(); y, a = globals()['m_' + w](); np.save(f'{O}mus_{w}.npy', y.astype(np.float32)); json.dump(a, open(f'{O}mus_{w}.json', 'w')); orch._C.clear(); gc.collect(); print('music', w, f'from {a:.2f}', f'{len(y) / SR:.1f} s, made in {time.time() - t0:.0f} s, peak {np.abs(y).max():.2f}', flush=True)

# ================================================================ 4. THE EFFECTS (recordings + computed air, metal, electricity). Every one is normalised; its action is at second `at`
def whoosh(d, f0, f1, peak=.75, octs=.9, seed=0, a=2.2, b=1.2, width=.7):
    """something passes: air whose colour moves from f0 to f1 Hz, loudest at `peak` of its length"""
    return pk(air(d, lambda u, f: band(f, f0 * (f1 / f0) ** u, octs) * np.where(u < peak, (np.maximum(u, 1e-4) / peak) ** a, np.maximum(0, (1 - u) / max(.01, 1 - peak)) ** b), seed, width, 1024))
def crack(seed=0, ms=12, lo=1200, hi=10000): n = int(ms * .008 * SR); return pk(filt(rng(seed).normal(0, 1, n) * np.exp(-np.arange(n) / (ms / 1000 * SR)), lo, hi, 1))
def boom(f=55, d=1.2, seed=0, knock=1.0, tail=.6):
    """a deep hit with a body a phone can play: a short low skin, five ringing partials, a dark cloud, a crack on top"""
    r = rng(seed); n = int(d * SR); low = sat(thud(f, f * 2.2, .055 + .055 * d, d, .0015, 30), 1.5); kn = sat(pk(modal(burst(4, r, 80, 4000), [(f * 2.3, .22, 1.), (f * 3.6, .17, 1.), (f * 5.2, .13, .9), (f * 7.9, .10, .7), (f * 11.5, .07, .5)], .4)), 2.); nz = pk(filt(r.normal(0, 1, n) * np.exp(-np.arange(n) / SR / (d * .22)), 70, 1200, 1)); return pk(fade(lay(d, (low, 0, .72), (kn, 0, .9 * knock), (nz, 0, .5 * tail), (crack(seed, 9, 900, 9000), 0, .55 * knock)), .0004, d * .3))
def front(x, amt=1.0, tau=.03, at=None):
    """gives a hit a face: the first 30 ms are up to twice as loud, the rest stays"""
    i = int((on(x) if at is None else at) * SR); t = (np.arange(len(x)) - i) / SR; g = 1 + amt * np.where(t >= -.001, np.exp(-np.maximum(t, 0) / tau), 0); return pk((x.T * g).T)
def paper(k, sp=1.0):
    """one piece of moving paper out of real recordings"""
    i, a, b = ((332112, .66, .80), (382654, 15.33, 15.62), (332112, .80, 1.12), (382654, 16.33, 16.62), (332112, 1.17, 1.45), (389465, .72, 1.02), (382654, 6.98, 7.22), (332112, 3.17, 3.45), (256508, .50, .82), (256508, 1.58, 1.86))[k % 10]; return R(i, a, b, sp, 170, 12000, .003, .05)
def page(k=0):
    """a big page turns and lands. It lands at .16"""
    return lay(.7, (whoosh(.26, 700, 2800, .62, .9, 200 + k), 0, .55), (paper(2, .85), .05, .55), (paper(5, 1.15), .10, .25), (sat(paper(0, .62), 1.6), .16, .95), (thud(125, 80, .04, .25), .16, .45), (crack(20 + k, 6, 900, 8000), .16, .25))
def slam(k=0, big=1.0):
    """a huge printed letter flies in and lands on paper. It lands at .13"""
    pre = whoosh(.17, 450, 2600, .80, .9, 100 + k); w = R(412550, .285, .45, (.52, .60, .47)[k % 3], 90, 7000, .0006, .08); p = paper(0, (.70, .80, .62)[k % 3]); return front(lay(.5 + .8 * big, (pre, 0, .30), (boom((74, 82, 68)[k % 3] / (.8 + .2 * big), .35 + .55 * big, 30 + k), .13, .50 + .40 * big), (sat(p, 1.6), .13, .70), (sat(w, 1.8), .13, .75)), .8, .025, .13)
def brass(f=930, d=.8, seed=1): return pk(modal(burst(1.4, rng(seed), 300, 12000), [(f, .42, 1.), (f * 1.593, .34, .9), (f * 2.38, .26, .8), (f * 3.60, .18, .6), (f * 5.18, .11, .45)], d))
def web_shot(seed=1, d=.34):
    """FSSHT: air under pressure, and a wet string that flies out"""
    a = air(d, lambda u, f: (band(f, 5000 * (1 - .5 * u), .85) + .55 * band(f, 1500, .7)) * np.minimum(1, u / .015) * np.exp(-u * 3.4), seed, .5, 512); w = R(394099, .11, .30, 1.15, 300, 12000, .0005, .08); q = stick(d, curve((0, 430), (1, 95)), [(1450, .03, 1.), (2300, .025, .8), (3700, .02, .6), (5200, .012, .4)], lambda u: (1 - u) ** 1.2, seed + 1, .12, .4, .5); b = bubbles(d, 230, 900, 5200, seed + 2, lambda u: (1 - u) ** 1.5); return pk(fade(lay(.55, (pk(a), 0, .85), (w, 0, .55), (q, .012, .36), (pk(b), 0, .34), (thud(210, 320, .022, .1, .001, 60), 0, .5), (crack(seed, 5, 2000, 12000), 0, .4)), .0004, .08))
def web_splat():
    """the web hits the glass in front of us: wet slap, then the string goes tight"""
    return pk(lay(.85, (sat(R(402402, .035, .42, .82, 90, 9000, .0005, .12), 1.6), 0, .9), (R(402402, .035, .42, 1.25, 200, 11000, .0005, .12), .018, .6), (sat(thud(150, 140, .035, .2, .001, 50), 1.5), 0, .55), (pk(bubbles(.5, 170, 500, 3600, 7, lambda u: (1 - u) ** 2)), .01, .32), (filt(S.twang(190, 9, .6, 5), 180, 5200), .02, .34), (crack(3, 7, 1500, 9000), 0, .35)))
def metal(sp=1.0, k=0):
    """heavy steel on steel"""
    return pk(lay(1.8, (sat(R(406197, .32, 1.35, sp, 50, 9000, .0006, .4), 1.6), 0, .95), (R(340495, .16 + .635 * (k % 2), .40 + .635 * (k % 2), .62 * sp, 120, 9000, .0006, .15), .002, .45), (R(386116, 0, .6, .42 * sp, 150, 8000, .0005, .35), 0, .40), (crack(60 + k, 7, 1500, 9000), 0, .45)))
def bolt(k=0, d=2.4, near=1.0):
    """lightning: a razor in the first millisecond, the sky tears, then it rolls away"""
    r = rng(90 + k); n = int(d * SR); t = np.arange(n) / SR; dens = 3000 * np.exp(-t * 10) + 160 * np.exp(-t * 3.2); x = np.where(r.random(n) < dens / SR, r.normal(0, 1, n) * (.35 + r.pareto(2.5, n)), 0); tear = pk(filt(np.clip(x, -4, 4), 700, 11000, 1)); a, b = ((361772, 8.70), (38244, 1.60), (361772, 14.22), (347854, 1.05), (243778, 1.14))[k % 5]
    body = R(a, b, b + 1.5, 1.12, 60, 9000, .0008, .8); hi = R(132929, 0, .7, 1.2 + .06 * (k % 3), 220, 12000, .0004, .45); roll = R(38244, 1.27, 4.6, .82, 40, 2600, .03, 1.2); y = lay(d, (sat(crack(90 + k, 5, 1400, 14000), 1.4), 0, .75 * near), (tear, 0, .80 * near), (sat(body, 1.5), 0, .80), (hi, .002, .62 * near), (roll, .10, .55), (sat(thud(46, 115, .28, 1.3, .001, 16), 1.5), 0, .60)); y = np.stack([y, np.roll(y, 420)], 1) * .5 + y[:, None] * .6; return front(fade(y, .0003, d * .45), .7, .03, .0)
def sparks(d, seed=0, dense=1.0):
    """electricity that jumps and crawls over metal"""
    a = R(396240, .75, min(4.4, .75 + d), 1.0, 500, 13000, .004, .08); b = R(341612, 1.10, min(3.7, 1.10 + d), 1.1, 400, 12000, .004, .08); r = rng(seed); n = int(d * SR); x = np.zeros(n)
    for q in np.sort(r.uniform(0, d - .03, int(26 * d * dense))): m = int(r.uniform(.004, .022) * SR); i = int(q * SR); tt = np.arange(m) / SR; z = np.sign(np.sin(2 * pi * r.uniform(90, 210) * tt)) * r.normal(.6, .5, m) * np.exp(-tt / .008); x[i:i + m] += z[:n - i][:m] * r.uniform(.3, 1)
    y = lay(d, (a, 0, .55), (b, 0, .45), (pk(filt(x, 700, 12000, 1)), 0, .75)); w = np.clip(.65 + .5 * wander(len(y), 7, r), .1, 1.6); return pk(fade(y * w, .004, .06))
def ignite(d=.8, f=98, seed=0):
    """two big lamps get power: a deep electric whoomp that opens like a throat"""
    t = T(d); r = rng(seed); u = t / d; y = 0
    for k in range(1, 30): y = y + np.sin(2 * pi * f * k * t * (1 + .002 * (k % 3)) + k) / k ** .7 * np.exp(-((np.log2(k * f) - np.log2(260 + 2600 * np.sin(pi * u ** .45) ** 2)) / 1.5) ** 2)
    y = y * np.minimum(1, t / .035) * np.exp(-u * 2.6) * (1 + .25 * np.sin(2 * pi * 31 * t)); return pk(fade(lay(d, (sat(thud(64, 70, .20, min(d, .8), .012, 18), 1.6), 0, .75), (pk(y), 0, .85), (sparks(min(d, .6), seed + 5) * np.linspace(1, 0, int(min(d, .6) * SR)), .02, .28), (R(249931, .705, .76, .55, 200, 9000, .0006, .03), 0, .45)), .001, .2))
def relay(k=0):
    """clack: a switch as big as a hand"""
    return pk(lay(.35, (R(249931, .705, .77, (.62, .70, .56)[k % 3], 150, 11000, .0005, .03), 0, .9), (R(386205, (1.765, 3.265, .445)[k % 3], (1.80, 3.30, .48)[k % 3], .60, 250, 9000, .0005, .015), .004, .55), (modal(burst(1.6, rng(k), 200, 8000), [(310, .06, 1.), (640, .05, .8), (1180, .03, .6), (2350, .02, .4)], .1) * 3, 0, .45), (thud(120, 90, .03, .15, .001), 0, .5)))
def hum(d, f=100, seed=0, br=1.0): t = T(d); return pk(sum(np.sin(2 * pi * f * k * t + k * 1.7) * g * br ** k for k, g in ((1, .5), (2, 1.), (3, .55), (4, .6), (5, .3), (6, .35), (8, .2), (10, .14))) * (1 + .12 * wander(len(t), 3, rng(seed))))
def wind(d, seed=0, f0=420, o=.8):
    r = rng(seed); w = 2 ** (.55 * np.interp(np.linspace(0, 1, 400), np.linspace(0, 1, 9), r.normal(0, 1, 9))); g = np.interp(np.linspace(0, 1, 400), np.linspace(0, 1, 11), r.uniform(.45, 1, 11)); c = lambda u, q: np.interp(u, np.linspace(0, 1, 400), q); return pk(air(d, lambda u, f: (band(f, f0 * c(u, w), o) + .35 * band(f, 3.1 * f0 * c(u, w), .35)) * c(u, g), seed, .9))
def spin(d, r0, r1, g0, g1, seed=0, f=260):
    """a hammer that turns in the air: whup whup whup, r0 -> r1 turns a second, g0 -> g1 loud"""
    n = int(d * SR); u = np.linspace(0, 1, n); ph = np.cumsum(r0 + (r1 - r0) * u) / SR; y = air(d, lambda q, fr: band(fr, f * (1 + .9 * q), .8) + .55 * band(fr, 3.6 * f * (1 + .9 * q), .6), seed, .6, 1024)[:n]; am = np.clip(np.sin(2 * pi * ph), 0, 1) ** 2.2; return pk(fade(y * (am * (g0 + (g1 - g0) * u ** 1.4))[:, None], .01, .02))
def blast():
    """a mountain bursts: the crack, the body, then stones for a long time"""
    y = lay(3.4, (sat(R(220062, .065, 3.2, .86, 40, 13000, .0005, 1.4, two=True), 1.5), 0, .85), (R(132929, 0, 2.6, .80, 45, 12000, .0004, 1.2, two=True), 0, .70), (R(388329, 0, 1.6, .66, 45, 9000, .0004, .8, two=True), .004, .60), (R(366086, .42, 3.6, .92, 120, 9000, .02, 1.4, two=True), .06, .40), (sat(boom(40, 2.2, 71, .8, 1.0), 1.3), 0, .85), (pk(S.rubble(2.4, 46, 9, 260, 1900)), .22, .42), (crack(72, 9, 1000, 12000), 0, .7)); return front(fade(y, .0003, 1.3), .9, .045, .0)
def rip(k):
    """a claw through paper and steel"""
    i, a, b, s = ((389465, .72, 1.05, .95), (390864, 1.69, 2.25, 1.10), (397449, .41, .80, 1.05))[k]; return pk(lay(.75, (sat(R(i, a, b, s, 200, 13000, .001, .12), 1.6), 0, .95), (R(245204, (5.97, 4.57, 6.83)[k], (6.25, 4.85, 7.12)[k], 1.1 + .08 * k, 900, 14000, .001, .15), 0, .55), (thud(150 + 20 * k, 150, .04, .2, .001, 40), 0, .55), (crack(80 + k, 6, 1500, 12000), 0, .45), (brass(1900 + 260 * k, .5, 80 + k), .004, .16)))
def ash(d=1.0):
    """he turns to ink and flakes: a dry whisper that the wind takes"""
    e = lambda u: np.sin(pi * np.clip(u, 0, 1) ** .45) ** 1.3; return pk(lay(d, (pk(strands(d, 3600, 1800, 9500, 5, e)), 0, .8), (pk(air(d, lambda u, f: band(f, 5200 - 2600 * u, .8) * e(u), 6, 1.0, 1024)), 0, .65), (fade(R(382654, 15.30, 16.2, .8, 700, 11000)[:int(d * .8 * SR)], .1, .3), .05, .22)))
def ray():
    """the shrinking light: a warbling column of sound; one step down in pitch at every jump, falling sparkles inside, power on and off"""
    a, b = HIT['ray'], HIT['rayoff'] + .16; d = b - a; t = T(d); st_ = np.zeros(len(t)); r = rng(3)
    for q in (HIT['zip1'], HIT['zip2'], HIT['zip3']): st_ -= 4.0 * np.clip((t - (q - a)) / .05, 0, 1)
    st_ += 1.1 * np.sin(2 * pi * 8.5 * t) - 14 * np.clip((t - (HIT['rayoff'] - a)) / .16, 0, 1) ** 1.5 - 9 * np.clip(1 - t / .09, 0, 1); f = 392 * 2 ** (st_ / 12); ph = 2 * pi * np.cumsum(f) / SR; y = sum(np.sin(ph * k + .6 * np.sin(ph * .5)) / k ** .8 for k in (1, 2, 3, 5)) + .5 * np.sin(ph * 1.503) + .5 * np.sin(ph * .5); y = y * (1 + .35 * np.sign(np.sin(2 * pi * 47 * t)) * .5); z = np.zeros((len(t), 2))
    for q in r.uniform(.05, d - .25, 46): m = int(r.uniform(.05, .13) * SR); s = np.arange(m) / SR; g = np.sin(2 * pi * np.cumsum(r.uniform(2600, 6200) * 2 ** (-s * 9)) / SR) * np.exp(-s * 32) * r.uniform(.2, 1); i = int(q * SR); z[i:i + m] += pan(g, r.uniform(-.9, .9))[:len(z) - i]
    e = np.clip(t / .05, 0, 1) * np.clip((d - t) / .10, 0, 1); q = lay(d, (st(pk(filt(y, 160, 6500))), 0, .75), (pk(z), 0, .42), (whoosh(d, 1500, 900, .15, 1.0, 5, .5, .5), 0, .22)); return pk(q * e[:len(q), None])
def zipp(k):
    """they get smaller: a funny falling zip, higher every time, with a pop at the end"""
    d = .25; t = T(d); u = t / d; f0 = (1250, 1850, 2750)[k]; f = f0 * 2 ** (-2.6 * u ** .8 + .10 * np.sin(2 * pi * 27 * t) * u); ph = 2 * pi * np.cumsum(f) / SR; y = (np.sin(ph) + .35 * np.sin(2 * ph) + .12 * np.sin(3 * ph)) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .02); br = filt(rng(k).normal(0, 1, len(t)), 1500, 9000) * .10 * (1 - u); return pk(lay(.5, (y + br, 0, .8), (R(434143, .685, .90, 1.7 + .45 * k, 150, 9000, .0005, .1), d - .015, .75), (thud(260 + 90 * k, 160, .02, .1, .001), d - .012, .4)))
def clink():
    """a glass as big as a house is put down over them"""
    ring = modal(burst(1.0, rng(5), 500, 14000), [(1046, 1.5, .7), (1911, 1.2, 1.), (2874, .9, .8), (4120, .65, .55), (5630, .4, .4), (7350, .25, .25)], 1.6); return pk(lay(1.9, (R(427389, .085, .40, .62, 250, 14000, .0005, .1), 0, .85), (R(406718, 1.055, 1.40, .80, 400, 14000, .0005, .15), .003, .45), (pk(ring), 0, .50), (sat(thud(92, 90, .10, .5, .001, 30), 1.5), 0, .60), (R(412550, .285, .45, .42, 80, 3000, .0006, .08), .001, .45)))
def knock(k=0, near=0):
    """a tiny fist on thick glass, heard from outside"""
    a = (1.845, 2.115, 3.115, .555)[k % 4]; return filt(pk(lay(.4, (R(235613, a, a + .13, 1.35, 150, 5000, .0005, .06), 0, .8), (modal(burst(1.2, rng(k), 300, 6000), [(740, .10, 1.), (1390, .07, .7), (2280, .04, .4)], .2) * 4, 0, .35))), 180, 1900 + 2600 * near, 1)
def spider(d):
    """eight hard feet walk over the glass"""
    r = rng(12); z = np.zeros((int((d + .3) * SR), 2)); t = .02
    while t < d:
        u = t / d; k = int(r.integers(0, 6)); y = R(*((406661, .447, .50), (406661, 1.315, 1.37), (406661, 2.355, 2.41), (326990, 1.648, 1.70), (326990, 3.097, 3.15), (406661, 3.185, 3.24))[k], r.uniform(.8, 1.35), 500, 12000, .0004, .02); y = lay(.16, (y, 0, .8), (modal(burst(.5, rng(int(t * 1e4)), 900, 12000), [(1911 * r.uniform(.97, 1.03), .05, 1.), (3300, .03, .6), (5200, .02, .4)], .1) * 3, 0, .35)); i = int(t * SR); q = pan(y, -.75 + 1.4 * u + r.uniform(-.2, .2)) * r.uniform(.35, 1); m = min(len(q), len(z) - i); z[i:i + m] += q[:m]; t += (.018 if r.random() < .55 else .085) * r.uniform(.7, 1.5)
    return pk(z)
def giant_breath(d, out=False, seed=0):
    """air in a chest as big as a house, right behind the glass"""
    e = (lambda u: np.sin(pi * u ** .6) ** 1.4) if out else (lambda u: np.sin(pi * u ** 1.5) ** 1.3); a = air(d, lambda u, f: (band(f, (330 if out else 520) * (1 - .25 * u if out else 1 + .4 * u), .75) + .5 * band(f, (900 if out else 1500), .5) + .7 * band(f, 130, .6)) * e(u), 30 + seed, .5); t = T(d); fl = 1 + .35 * np.sin(2 * pi * (23 if out else 0) * t); y = pk(a) * fl[:len(a), None]; s = R(399642, 1.45, 2.05, .42, 60, 2400, .1, .3); return pk(lay(d, (y, 0, .8), (s * .8, d * .15, .35 if out else 0)))
def heart(v=1.0): h = lambda f: sat(pk(lay(.3, (thud(f, 40, .07, .3, .006, 26), 0, 1.), (thud(f * 2.6, 60, .035, .2, .004, 30), 0, .6), (thud(f * 4.6, 90, .022, .15, .003, 40), 0, .45))), 1.7); return pk(lay(.6, (h(54), 0, 1.), (h(47), .21, .7))) * v
def marker(d, seed=0): return pk(fade(stick(d, curve((0, 700), (.5, 1100), (1, 800)), [(2100, .012, 1.), (2900, .010, .8), (4300, .006, .5)], lambda u: np.sin(pi * u) ** .5, seed, .2, .4, .7), .01, .02))
def far(x, k):
    """k = 0 near ... 1 at the end of a long hall"""
    return wet(filt(x, None, 9000 * (1 - .82 * k), 1), 'cloud', .10 + .42 * k, 1 - .45 * k, 1.2)
def effects():
    B = np.zeros((N, 2)); H = HIT; g = lambda t, x, v=0., p=None, at=0.: put(B, t, x, v, p, at)
    # ---- S01 the fist, the web
    g(H['punch'], front(lay(1.2, (boom(68, .8, 1), 0, .9), (sat(R(386100, 0, .75, .60, 220, 11000, .0004, .4), 1.4), 0, .60), (brass(910, .9, 2), .002, .42), (whoosh(.30, 2600, 300, .06, 1.1, 2, 1, 1.6), 0, .55), (sat(paper(0, .7), 1.5), 0, .35)), .8, .03, 0.), -2)
    for k, t in enumerate((.12, .20, .275, .345, .41, .47, .525, .575, .62, .66)): a = (.447, 1.765, 1.945, 2.085, 3.265, 3.635)[k % 6]; g(t, lay(.12, (R(386205, a, a + .035, 1.0 + .05 * k, 700, 13000, .0004, .012), 0, .9), (brass(2300 + 140 * k, .06, k), 0, .30)), -23 + .8 * k, .25)
    t = T(.62); u = t / .62; gl = sum(np.sin(2 * pi * np.cumsum(f * 2 ** (u ** 2 * 9 / 12)) / SR) * a for f, a in ((392, 1.), (523, .8), (784, .7), (1175, .4))) * u ** 2.2 * (1 + .3 * np.sin(2 * pi * (9 + 14 * u) * t)); g(.10, fade(pk(gl), .05, .006), -19)
    g(H['shot'], web_shot(1), -5, .1); g(H['splat'], web_splat(), -5); g(H['yank'] - .02, S.twang(98, 7, .8, 3), -15); g(H['yank'], S.rope_creak(.76, 10, 85, 3, .8), -10.5); g(A_['S02'], whoosh(.78, 240, 3000, .97, .9, 3, 2.4), -7, at=.76)
    # ---- S02 she lands
    q = H['land']; g(q - .12, whoosh(.14, 1800, 500, .7, 1., 8), -14); g(q, lay(1.0, (boom(64, .8, 3, 1., .8), 0, .9), (sat(R(62304, 2.295, 2.62, .85, 60, 7000, .0008, .1), 1.6), 0, .70), (R(62304, 1.405, 1.6, .9, 60, 7000, .0008, .08), .034, .55), (pk(S.rubble(.6, 60, 3, 900, 4200)), .03, .16), (whoosh(.7, 1100, 420, .10, 1., 9, 1, 1.8), .02, .30)), -4.5)
    for k, (t, s, v, p) in enumerate(((2.96, 1.1, -13, -.4), (3.20, .82, -11, .4), (3.42, .95, -12, -.3), (3.62, .75, -15, .3), (4.02, .9, -20, -.4), (4.45, .8, -21, .3))): g(t, lay(.5, (R(244976, .05, .45, s, 90, 7000, .004, .1), 0, .8), (R(280205, 7.15, 7.42, 1.1 * s, 250, 8000, .01, .08), .01, .5), (whoosh(.22, 500, 1100, .4, .9, 40 + k), 0, .3)), v, p, .03)
    g(H['rise'], whoosh(.42, 320, 1500, .8, .8, 11), -17)
    # ---- P02 the old pages: 1941 -> 1962
    g(H['p02'], page(0), -6, None, .10); g(H['oldweb'], web_shot(5, .22), -13, .35); g(5.24, marker(.13, 1), -27, -.1); g(5.32, marker(.14, 2), -27, .1); g(H['stamp1'], slam(0, .8), -4.5, None, .13); g(H['page2'], page(1), -6.5, None, .10); g(H['page3'], page(2), -7, None, .10)
    n_ = 17; u = np.linspace(0, 1, n_); ty = (6.56, 6.78, 9.07, 13.51, 13.89, 14.49, 14.93)
    for k, w in enumerate(np.interp(u, 3 * np.linspace(0, 1, 60) ** 2 - 2 * np.linspace(0, 1, 60) ** 3, np.linspace(0, 1, 60))): a = ty[k % 7]; g(H['count0'] + w * (H['count1'] - H['count0']), R(360603, a - .005, a + .045, .9 + .03 * k, 250, 12000, .0005, .015), -15 + .3 * k, (-.3, .3)[k % 2], .006)
    g(H['plus21'], slam(1, 1.0), -3.5, None, .13)
    # ---- P03 the flight through the pages
    t, k = H['tunnel'] + .02, 0
    while t < 8.56: u = (t - 7.0) / 1.6; w = .24 - .13 * u; g(t, lay(w + .15, (whoosh(w, 500 + 500 * u, 1900 + 2200 * u, .5, .8, 300 + k), 0, .75), (paper(k * 3 + 1, 1.0 + .7 * u), w * .22, .70)), -15 + 8 * u, (-.85, .85, -.45, .6)[k % 4], w * .5); t += .150 - .112 * u; k += 1
    g(8.62, whoosh(1.55, 130, 1500, .97, 1.1, 12, 2.6), -8, at=1.52); g(8.72, whoosh(.34, 300, 90, .5, .9, 13), -16)
    # ---- S04a the robot
    m = R(340686, 12.2, 12.62, 1.0, 90, 6000, .05, .04); g(H['foot'], fade(bend(m, (0, 0), (1, 5)), .12, .02), -13, .1, .33)
    g(H['foot'], front(lay(3.0, (sat(boom(44, 2.6, 21, 1.0, 1.2), 1.3), 0, .85), (metal(.50, 0), 0, .90), (R(367622, .035, 2.2, .82, 60, 11000, .0006, .9, two=True), .004, .60), (pk(S.rubble(1.5, 70, 5, 380, 2600)), .05, .30), (R(320330, 2.445, 4.0, .82, 250, 10000, .004, .6), .05, .34), (crack(22, 10, 900, 11000), 0, .8)), 1.0, .04, 0.), 0)
    g(H['whip'] + .40, whoosh(.52, 260, 3400, .86, .9, 14, 2.0), -8, at=.45); g(H['eyes1'], ignite(.95, 92, 1), -4.5)
    # ---- P04 its cover
    g(H['p04'], page(3), -6, None, .10); g(H['cents'], slam(2, .7), -6, None, .13); g(H['page4'], page(4), -8, None, .10); g(H['iron'], lay(1.5, (slam(0, 1.1), 0, .9), (R(386111, 0, .9, .60, 200, 9000, .0005, .5), .13, .34)), -3.0, None, .13); g(H['iron'] + .12, slam(1, .3), -11, -.3, .13); g(H['y63'], slam(2, .5), -7.5, .3, .13)
    # ---- S04b the hatch, the hand, the fist
    q = H['hatch']; g(q, front(lay(1.0, (sat(R(334683, .80, 1.15, .52, 120, 9000, .0006, .15), 1.5), 0, .9), (R(334683, 3.47, 3.62, .6, 150, 8000, .0006, .06), .19, .7), (R(48980, .035, .3, .7, 90, 8000, .0006, .1), .19, .5), (boom(80, .6, 24, 1., .4), .19, .5)), .5), -6.5, -.1); g(q + .03, fade(R(234782, .18, 1.2, .9, 900, 13000, .02, .5), .01, .4), -15, .3); g(q + .05, fade(R(424971, 6.9, 7.9, 1.0, 700, 11000, .05, .5), .05, .4), -18, -.4); g(q + .10, fade(R(172407, .62, 1.75, .62, 250, 6000, .05, .3), .08, .3), -19, .2)
    g(H['lift'], fade(bend(R(340686, 12.2, 13.6, 1.05, 90, 6500, .08, .1), (0, -2), (.5, 2), (.9, 4), (1, -3)), .12, .15), -11.5); g(H['lift'] + .05, fade(R(116608, 10.45, 10.95, .55, 300, 7000, .03, .1), .03, .1), -16, .3); g(13.02, fade(R(116608, 4.76, 5.1, .6, 300, 7000, .02, .08), .02, .08), -22, -.3)
    g(H['shut'], front(lay(2.0, (metal(.72, 1), 0, .95), (sat(boom(58, 1.2, 23, 1., .8), 1.3), 0, .70), (R(48980, .035, .45, .8, 90, 9000, .0006, .15), 0, .50)), .9, .035, 0.), -2.0)
    for k in range(13): a = (.0, .285, 1.495, 3.205, 4.555, 4.795)[k % 6]; g(13.66 + .020 * k + .0011 * k * k, R(386208, a, a + .025, .75 - .012 * k, 400, 11000, .0004, .010), -19 - .5 * k, .35)
    g(H['eyes2'], ignite(.55, 110, 2), -8); g(H['fist'], fade(bend(R(340686, 7.1, 7.62, 1.1, 90, 6000, .05, .03), (0, 0), (1, 9)), .06, .01), -13); g(H['lens'], whoosh(.46, 150, 1500, .97, 1.0, 15, 2.6), -5, at=.445)
    g(H['lens'], front(lay(2.0, (sat(boom(50, 1.6, 24, 1.1, 1.0), 1.4), 0, .85), (metal(.62, 0), 0, .90), (R(340494, .115, .4, .7, 150, 9000, .0005, .2), 0, .50), (crack(25, 9, 1200, 12000), 0, .7)), 1.0, .04, 0.), -.5)
    # ---- S05a, P05, S05b the hammer
    g(14.60, fade(wind(2.0, 2, 380), .15, .25), -21); g(H['bolt1'], bolt(0, 2.6), -.5); g(H['bolt1'] + .10, sparks(1.30, 2) * np.linspace(1, .55, int(1.30 * SR)), -14, .2); g(H['bolt1'] + .08, fade(hum(1.32, 100, 1, 1.05), .02, .1), -26); g(H['bolt2'], bolt(1, .9, 1.2), -10, -.3)
    g(H['p05'], page(5), -7, None, .10); g(H['p05'] + .02, bolt(2, .6, 1.3), -12); g(H['thor1'], slam(0, 1.0), -4, None, .13); g(H['thor2'], slam(1, .5), -8.5, -.4, .13); g(H['y62'], slam(2, .5), -7.5, .3, .13)
    g(H['wind'] + .38, whoosh(.42, 180, 1100, .95, .9, 16, 2.2), -11, at=.40); g(H['wind'] + .02, stick(.34, curve((0, 24), (1, 90)), [(240, .06, 1.), (430, .05, .8), (820, .03, .6), (1500, .02, .4)], lambda u: .3 + .7 * u, 5), -24, .2)
    g(H['throw'], lay(.8, (whoosh(.55, 2600, 240, .10, 1.1, 17, 1.2, 1.5), 0, .85), (sat(thud(72, 130, .10, .5, .004, 22), 1.6), .01, .60), (R(395265, .015, .3, .7, 150, 9000, .001, .1), .01, .55)), -4.5, None, .03); g(17.92, spin(.36, 11, 17, .25, 1.0, 18, 250), -6, at=.345)
    g(H['blast'], blast(), 0); g(18.98, spin(.46, 9, 19, .12, 1.0, 19, 300), -7, at=.45); g(H['catch'], whoosh(.46, 260, 2800, .97, .9, 20, 2.6), -8, at=.445)
    g(H['catch'], front(lay(2.0, (sat(R(386116, 0, 1.4, .50, 150, 11000, .0004, .8), 1.4), 0, .80), (sat(R(48980, .035, .45, .8, 90, 9000, .0005, .15), 1.5), 0, .60), (sat(boom(50, 1.4, 26, 1.1, .8), 1.3), 0, .90), (brass(420, 1.2, 27), 0, .26)), 1.0, .035, 0.), -1); g(H['catch'] + .015, bolt(3, 1.6), -5); g(H['catch'] + .06, sparks(.42, 4), -13, -.2)
    # ---- S06a, P06 the panther
    g(19.48, fade(wind(2.0, 5, 300, .7), .1, .15), -29); g(H['glow'], fade(R(394338, .30, 1.30, .62, 1200, 13000, .06, .6), .05, .5), -20); g(H['leap'], lay(.7, (R(244976, .05, .5, .66, 80, 6000, .004, .15), .02, .8), (R(280205, 7.15, 7.85, 1.0, 200, 7000, .01, .2), 0, .6), (whoosh(.55, 700, 260, .25, .9, 21), 0, .55)), -10, None, .05)
    g(20.24, pk(fade(air(1.15, lambda u, f: band(f, 170 - 60 * u, .8) + .25 * band(f, 420, .5), 22, .8), .2, .06)), -17); [g(t, heart(), v) for t, v in ((20.34, -9), (20.86, -7.5))]; g(H['rip'], whoosh(.40, 280, 5200, .97, .9, 23, 3.0), -11, at=.385)
    for k in range(3): g(H['rip'] + .052 * k, rip(k), -2.5 - .4 * k, (-.55, 0, .55)[k])
    g(H['rip'], boom(58, .9, 28, 1., .5), -5); g(H['p06'], page(6), -9, None, .06); g(H['pan1'], slam(1, .8), -6, None, .13); g(H['pan2'], slam(2, .5), -9, .3, .13); g(H['ink'], ash(1.05), -12, at=.05)
    # ---- S07 the laboratory
    lab = np.concatenate([R(256788, 2.95, 7.6, .82, 180, 3600, .2, .2), R(256788, 9.0, 11.0, .78, 180, 3600, .2, .2)])[:int(6.2 * SR)]; g(24.70, fade(lay(len(lab) / SR, (lab, 0, .8), (np.resize(R(388549, .3, 3.3, .7, 150, 2500, .1, .1), len(lab)), 0, .45)), .25, .3), -23, -.35); g(24.72, fade(hum(5.75, 100, 2, .92), .3, .2), -34); [g(t, S.wet(pk(S.modal(burst(.8, rng(k), 500, 9000), [(1150 * s, .05, 1.), (2100 * s, .03, .5)], .1)), 'cloud', .5, 1., .8), -23, p) for k, (t, s, p) in enumerate(((24.92, 1., .5), (25.95, 1.2, -.5)))]
    g(H['flash1'], bolt(1, 2.2, .85), -7.5, .25); g(H['flash2'], bolt(4, 2.2, .75), -9.5, -.25); ru = R(243778, 1.15, 4.4, 1.15, 34, 420, .12, .5); ru = ru[:int(1.55 * SR)]; g(25.18, fade(ru * np.interp(np.linspace(0, 1, len(ru)), (0, .3, .75, 1), (.8, .6, .7, 1.25)), .1, .05), -6.5); g(25.40, fade(R(38244, 2.0, 5.5, 1.0, 34, 300, .2, .4)[:int(1.2 * SR)], .2, .08), -10)
    g(H['lamp1'], relay(0), -15, .15); g(H['lamp1'] + .15, relay(1), -21, .15); g(H['lamp1'] + .01, fade(hum(1.28, 120, 3, 1.0), .004, .02), -31, .15); g(H['lamp2'], relay(2), -12.5, -.15); g(H['lamp2'] + .15, relay(1), -21, -.15); g(H['lamp2'] + .01, fade(hum(.88, 150, 4, 1.0), .004, .02), -31, -.15)
    g(H['doom'], whoosh(.55, 130, 1600, .97, 1., 24, 3.0), -11, at=.53); g(H['doom'], bolt(0, 3.0, 1.1), 0); g(H['doom'], front(boom(42, 2.8, 29, 1., 1.3), .8, .04, 0.), -2.5); g(H['name'], slam(0, 1.2), -3.5, None, .13); g(H['name'] + .12, slam(1, .3), -11, -.3, .13); g(27.12, sparks(.22, 6), -15, .4); g(H['y62b'], slam(2, .6), -6.5, .3, .13)
    for k, (a, d, v, p) in enumerate(((28.22, .55, -12, -.4), (28.70, .45, -14, .4), (29.12, .40, -13, -.2), (29.62, .50, -12, .3), (30.00, .40, -12, -.3))): g(a, sparks(d, 10 + k, 1.4), v, p)
    g(28.20, fade(hum(2.2, 100, 5, 1.06) * (1 + .5 * wander(int(2.2 * SR), 9, rng(6))), .05, .05), -24); g(H['bolt3'], bolt(2, 1.6, .9), -5, .2); g(H['bolt4'], bolt(3, 1.8, 1.), -3, -.2)
    # ---- S08a they shrink; S08b under the glass
    g(H['ray'], ignite(.45, 130, 7), -10); g(H['ray'], ray(), -13); [g(H[f'zip{k + 1}'], zipp(k), -9 + .5 * k, (-.25, .25, 0)[k]) for k in range(3)]; g(H['clink'], whoosh(.34, 1100, 170, .92, 1., 25, 1.6), -9, at=.31); g(H['clink'], clink(), -3.5)
    g(32.55, fade(hum(2.86, 100, 8, .85), .3, .01), -36); [g(t, knock(k, 0), v, p) for k, (t, v, p) in enumerate(((32.93, -13, -.3), (33.05, -14, -.3), (33.36, -13, .3), (33.48, -14, .3), (33.60, -13, .3), (33.96, -12, -.3), (34.08, -13, -.3), (34.44, -12, .3), (34.55, -13, .3), (35.10, -11, -.2), (35.21, -11, -.2), (35.31, -10, -.2)))]
    g(32.95, spider(2.42), -14); g(32.80, giant_breath(1.05, False, 1), -14); g(33.95, giant_breath(1.35, True, 2), -11); [g(t, heart(), v) for t, v in ((33.70, -14), (34.25, -12), (34.72, -10.5), (35.10, -9))]
    B[int(H['stop'] * SR):int(35.80 * SR)] *= 0; j = int(.010 * SR); i = int(H['stop'] * SR); B[i - j:i] *= np.linspace(1, 0, j)[:, None]
    # ---- S09 the two names, what everybody calls them today
    g(H['jan'], slam(0, 1.1), -2.5, None, .13); g(H['jan'], whoosh(.22, 400, 2600, .97, .9, 26, 2.0), -12, at=.21); g(H['wanda'], front(lay(1.8, (slam(1, 1.0), 0, .75), (sat(boom(48, 2.0, 31, 1., 1.2), 1.3), .13, .9)), .9, .035, .13), -1, None, .13); g(H['split'], lay(.6, (R(394338, .14, .60, 1.2, 900, 14000, .001, .2), 0, .5), (whoosh(.30, 700, 3000, .3, .9, 27), 0, .7), (paper(5, 1.2), 0, .4)), -8); g(H['small'], slam(2, .7), -7, None, .13); g(H['wasp'], slam(0, .8), -5, -.25, .13); g(H['witch'], slam(1, .9), -4, .25, .13)
    # ---- P10 paper heroes, NOT MARVEL, the lights go out
    g(H['p10'], page(7), -8, None, .06)
    for k, (t, p) in enumerate(((41.30, -.5), (41.80, -.15), (42.22, .25))): g(t, lay(.5, (sat(paper(0, 1.05 + .1 * k), 1.4), .03, .8), (paper(3, 1.2), 0, .4), (R(434143, (.685, 2.095, 3.475)[k], (.685, 2.095, 3.475)[k] + .15, 1.2 + .15 * k, 120, 8000, .0006, .08), .03, .55)), -10, p, .03)
    g(H['notm'], front(lay(1.8, (slam(2, 1.0), 0, .85), (sat(boom(50, 1.8, 32, 1.1, 1.0), 1.3), .13, .85), (metal(.9, 1)[:int(.5 * SR)] * np.linspace(1, 0, int(.5 * SR)), .13, .25)), .9, .035, .13), -.5, None, .13); g(H['fly'], whoosh(1.25, 1700, 260, .22, 1., 28, 1.0, 1.6), -14); r = rng(33); m = 15
    for k in range(m): u = k / (m - 1); t = H['dark0'] + (H['dark1'] - H['dark0']) * u ** .85; g(t, far(relay(k), .15 + .75 * u), -5.0 - 8.0 * u, (-.6, .5, -.2, .7, 0)[k % 5])
    for k, t in enumerate((46.13, 46.21, 46.335, 46.42)): g(t, lay(.12, (relay(1), 0, .5), (fade(hum(.07, 120, k, 1.1), .002, .01), 0, .6)), -20, .1)
    # ---- P11 who copied who, and the thread that pulls us back to the start
    g(H['p11'], page(8), -8, None, .06); g(H['who1'], slam(0, 1.2), -2, None, .13); g(H['copied'], slam(1, 1.2), -2, None, .13); g(H['who2'], front(lay(1.6, (slam(2, 1.0), 0, .8), (sat(boom(48, 1.8, 34, 1., 1.2), 1.3), .13, .9)), .9, .035, .13), -.5, None, .13)
    g(H['thread'], web_shot(9, .30), -5, .3); g(H['thread'] + .10, S.twang(120, 10, .6, 9), -15); g(H['thread'] + .08, S.rope_creak(.48, 20, 120, 13, .6), -14); g(DUR, whoosh(.95, 170, 3600, .985, 1.0, 29, 2.6), -4, at=.945); B[-int(.004 * SR):] *= np.linspace(1, .4, int(.004 * SR))[:, None]
    return filt(B, 28)
# ================================================================ 5. THE VOICE
# small repairs at the edges of the slices in cut.py: (file, from) -> (from, to, shift in the film, faster). No word is cut, no tail sounds twice; "1940" (Thor) and "1941" (Panther) are a little faster, so they end before the next words begin
EDIT = {('l01_2', 0): (0, 2.70, 0, 1), ('l02_1', .72): (.72, 2.06, 0, 1), ('l02_1', 2.05): (2.13, 3.88, 0, 1), ('l04_1', 0): (0, 1.10, 0, 1), ('l04_1', 1.25): (1.32, 2.46, 0, 1), ('l04_1', 2.62): (2.64, 3.915, 0, 1), ('l04_1', 3.98): (4.03, 5.74, 0, 1), ('l05_1', .90): (1.00, 1.90, -.10, 1.25), ('l06_1', 1.35): (1.44, 2.52, -.03, 1.13), ('l06_1', 2.62): (2.68, 3.83, 0, 1), ('l06_1', 3.74): (3.86, 4.80, 0, 1), ('l07_2', .06): (.06, 1.58, 0, 1), ('l07_2', 3.24): (3.24, 4.68, 0, 1), ('l08_2', .50): (.50, 1.40, 0, 1), ('l08_2', 1.64): (1.64, 3.96, 0, 1), ('l08_2', 4.24): (4.24, 5.10, 0, 1), ('l12_1', .46): (.46, 3.12, 0, 1), ('l10_2', 0): (0, 1.44, 0, 1), ('l10_2', 2.88): (2.88, 4.32, 0, 1), ('l11_1', 0): (0, 2.10, 0, 1)}
def follow(x, att=.004, rel=.09, hop=48):
    """level of a sound over time in dB, one value per ms"""
    k = len(x) // hop; e = np.sqrt((x[:k * hop].reshape(k, hop) ** 2).mean(1) + 1e-12); L = 20 * np.log10(e); a, r = math.exp(-hop / SR / att), math.exp(-hop / SR / rel); o = np.empty(k); c = -80.
    for j, v in enumerate(L): q = a if v > c else r; c = q * c + (1 - q) * v; o[j] = c
    return o
def up(g, n, hop=48): return np.interp(np.arange(n), np.arange(len(g)) * hop + hop / 2, g)
def squeeze(x, thr, ratio, att=.004, rel=.09): L = follow(x, att, rel); return x * db(up(-np.maximum(0, L - thr) * (1 - 1 / ratio), len(x)))
def voice():
    """clean, close, even: rumble out, a little less box, a little more consonant, soft s, two gentle compressors, a touch of room. Returns the voice and its phrases"""
    V = np.zeros(N); W = []; C = {}
    for f, a, b, t in cut.VOICE:
        if f not in C:
            x, sr = sf.read(f'{P}/vo/{f}.wav'); x = x.mean(1) if x.ndim > 1 else x; x = soxr.resample(x, sr, SR); x = filt(x, 85, None, 2); x = bell(x, 290, -2.8, .9); x = bell(x, 3300, 3.0, .8); x = bell(x, 8000, 1.5, .8); hi = ss.sosfiltfilt(ss.butter(2, 5200 / (SR / 2), 'high', output='sos'), x); L = follow(hi, .001, .04); ref = np.percentile(L, 97); g = db(up(-np.clip((L - (ref - 5)) * .7, 0, 7), len(x))); x = x - hi * (1 - g); x = x * db(-20 - level(x, 70)); x = squeeze(x, -24, 3.0); x = squeeze(x, -18, 2.5, .001, .05); C[f] = x * db(-20 - level(x, 70))
        a2, b2, sh, fast = EDIT.get((f, a), (a, b, 0, 1)); y = C[f][int(a2 * SR):int(b2 * SR)].copy(); t2 = t + (a2 - a) + sh
        if fast != 1: y = S.rb(y, fast, 0, True)
        y = fade(y, .008, .045); i = int(t2 * SR); m = min(len(y), N - i); V[i:i + m] += y[:m]; W.append((f, a, t2, t2 + len(y) / SR))
    r = rng(77); n = int(.42 * SR); tt = np.arange(n) / SR; ir = np.stack([filt(r.normal(0, 1, n) * np.exp(-tt * 6.9 / .34) * np.clip((tt - .009) / .006, 0, 1), 220, 6500, 1) for _ in range(2)], 1); ir /= np.sqrt((ir ** 2).sum(0)); room = np.stack([ss.oaconvolve(V, ir[:, c])[:N] for c in range(2)], 1); return st(V) + room * db(-21), V, W

# ================================================================ 6. THE MIX
LV = dict(vo=0.0, mus=0.0, fx=0.0)                                                                       # change these to make the voice / the music / the effects louder or softer (dB)
NEED = 8.0                                                                                               # the voice is at least so many dB above music and effects between 300 Hz and 4 kHz, in every phrase
RIDE = [(0, 5), (.4, 6.5), (2.6, 6.5), (3.2, 5.5), (4.2, 5.5), (4.4, 7), (5.0, 5), (5.6, 7), (8.6, 6.5), (8.8, 4), (9.3, 6), (13.5, 7), (13.7, 5), (14.6, 5), (14.7, 1.5), (15.4, 4), (17.1, 4.5), (17.3, 7), (18.0, 3), (18.3, 5), (18.9, 5), (19.05, 3), (19.48, 3), (19.52, 11), (21.1, 9), (21.40, 1), (21.72, 0), (21.95, 2), (22.5, 7), (23.2, 11), (24.7, 12), (24.9, 11), (26.3, 5), (26.48, 2), (27.4, 3), (28.2, 4), (29.3, 5), (29.45, 1.5), (30.40, 1), (30.44, 18), (32.3, 14), (32.36, 9), (33.9, 6), (35.4, 3), (35.9, 3), (37.0, 4), (38.0, 3.5), (38.1, 7), (40.5, 5), (41.15, 2), (41.25, 1), (41.6, 6), (42.5, 5), (42.6, 3), (43.0, 6), (44.3, 6), (46.5, 6.5), (46.6, 6), (47.1, 4), (49.45, 3)]   # the hand on the music fader: (film second, dB)
FXRIDE = [(0, 0), (18.33, 0), (18.42, -9), (18.95, -9), (18.985, 0), (49.45, 0)]                                    # the hand on the effects fader
FREE = [(HIT[k], .055) for k in ('foot', 'iron', 'shut', 'throw', 'pan1', 'flash1', 'flash2', 'name', 'bolt3', 'clink', 'jan', 'wanda', 'wasp', 'witch', 'who1', 'copied', 'who2', 'plus21', 'land', 'cents')] + [(HIT[k], .035) for k in ('thor1', 'thor2', 'y62', 'pan2', 'catch')] + [(HIT['blast'] + .01, .30), (HIT['notm'], .40), (HIT['bolt4'], .40)]                # here a hit may step in front of the voice for 0.05 s (its crack), then the voice is in front again; the mountain, the stamp and the last thunder may do it longer, because nobody speaks
def bands(x): lo = ss.sosfiltfilt(ss.butter(2, 230 / (SR / 2), output='sos'), x, axis=0); hi = ss.sosfiltfilt(ss.butter(2, 5500 / (SR / 2), 'high', output='sos'), x, axis=0); return lo.astype(np.float32), (x - lo - hi).astype(np.float32), hi.astype(np.float32)
def talk(x): return ss.sosfilt(ss.butter(4, (300 / (SR / 2), 4000 / (SR / 2)), 'band', output='sos'), x, axis=0)
def rms(x): return 10 * math.log10(float((x ** 2).mean()) + 1e-14)
def soft(x, top, knee=5.0):
    """rounds off the highest points of the drums and explosions (4 times finer grid, so nothing hisses); small speakers hear the lows better this way"""
    a, b = db(top - knee), db(top); y = ss.resample_poly(x.astype(np.float32), 4, 1, axis=0); q = np.abs(y); w = q > a; y[w] = np.sign(y[w]) * (a + (b - a) * np.tanh((q[w] - a) / (b - a))); return ss.resample_poly(y, 1, 4, axis=0)[:len(x)].astype(np.float32)
def shelf(x, f0, gain):
    """less (or more) of everything below f0"""
    lo = ss.sosfilt(ss.butter(1, f0 / (SR / 2), output='sos'), x, axis=0); return x + lo * (db(gain) - 1)
def load_music():
    M = np.zeros((N, 2))
    for w in 'ABCDEFGHIJK':
        y = np.load(f'{O}mus_{w}.npy').astype(np.float64); a = json.load(open(f'{O}mus_{w}.json')); i = int(round(a * SR)); y = (y[-i:], 0)[0] if i < 0 else y; put(M, max(0, a), y)
    return M
def mix(stems=False):
    VO, V, W = voice(); L = follow(V, .001, .03); on_ = (L > -46).astype(float); k = len(on_); p = on_.copy()
    p = np.maximum.reduce([np.roll(on_, -j) for j in range(0, 41, 5)] + [np.roll(on_, j) for j in range(0, 61, 5)]); q = 0.; o = np.empty(k); ga, gr = math.exp(-1 / 14), math.exp(-1 / 75)              # goes down 40 ms before the voice, comes back softly after it
    for j in range(k): q = (ga if p[j] > q else gr) * q + (1 - (ga if p[j] > q else gr)) * p[j]; o[j] = q
    t = np.arange(N) / SR; free = np.zeros(N)
    for a, d in FREE: i, j = int((a - .02) * SR), int((a + d + .06) * SR); q = t[i:j]; free[i:j] = np.maximum(free[i:j], np.clip((q - a + .006) / .004, 0, 1) * np.clip((a + d + .035 - q) / .035, 0, 1))
    keep = 1 - .85 * free; duck = (up(o, N) * keep)[:, None].astype(np.float32); X = {}
    for n_, x, d in (('mus', load_music() * db(np.interp(t, *zip(*RIDE)))[:, None], (3.5, 6.5, 5.0)), ('fx', np.load(O + 'fx.npy').astype(np.float64) * db(np.interp(t, *zip(*FXRIDE)))[:, None], (2.0, 6.0, 4.0))): lo, mi, hi = bands(shelf(x, 95, -3.5) * db(LV[n_])); X[n_] = (lo * db(-d[0] * duck), mi * db(-d[1] * duck), hi * db(-d[2] * duck)); del x; gc.collect()
    VO = VO * db(LV['vo'] + 5.0); vt = talk(VO); extra = np.zeros(N)
    for rnd in range(4):                                                                                 # phrase by phrase: is the voice clear enough? If not, the middle of the rest goes down there
        rest = talk((X['mus'][1] + X['fx'][1] + .5 * X['mus'][2] + .5 * X['fx'][2]) * db(-extra * keep)[:, None] + (X['mus'][0] + X['fx'][0]) * db(-.5 * extra * keep)[:, None])
        for f, a0, a, b in W:
            i, j = int(a * SR), int(b * SR); s_ = L[int(a * 1000):int(b * 1000)] > -40; idx = np.flatnonzero(s_); i, j = i + idx[0] * 48, i + idx[-1] * 48 + 48; d = rms(vt[i:j]) - rms(rest[i:j])
            if d < NEED: extra += min(9, NEED - d + .4) * np.clip((t - i / SR + .06) / .05, 0, 1) * np.clip((j / SR + .10 - t) / .09, 0, 1)
        extra = np.minimum(extra, 16)
    e = db(-extra * keep)[:, None].astype(np.float32); e2 = np.sqrt(e); rest = (X['mus'][0] + X['fx'][0]) * e2 + (X['mus'][1] + X['fx'][1]) * e + (X['mus'][2] + X['fx'][2]) * (.4 + .6 * e); g0 = -14.0 - S.lufs(VO + rest); p0 = 20 * math.log10(np.abs(rest).max()) + g0; rest = soft(rest, -1.4 + 1.0 - g0); rt = talk(rest); print(f'gain at the end {g0:+.1f} dB, highest point of the hits before rounding {p0:+.1f} dB')
    y, lu, tp = S.master(VO + rest, -14.0, -1.4); y = y[:N]; sf.write(P + '/mix.wav', y, SR, subtype='PCM_24'); print(f'mix.wav {len(y)} samples = {len(y) / SR:.3f} s | loudness {lu:.2f} LUFS | true peak {tp:.2f} dB | highest sample {np.abs(y).max():.3f}')
    if stems: [sf.write(f'{O}stem_{n_}.wav', (z * .5).astype(np.float32), SR) for n_, z in (('vo', VO), ('mus', X['mus'][0] * e2 + X['mus'][1] * e + X['mus'][2] * e), ('fx', X['fx'][0] * e2 + X['fx'][1] * e + X['fx'][2] * e))]
    H = json.load(open(P + '/hear.json')); worst = 99
    for f, a0, a, b in W:
        s_ = L[int(a * 1000):int(b * 1000)] > -40; idx = np.flatnonzero(s_); i, j = int(a * SR) + idx[0] * 48, int(a * SR) + idx[-1] * 48 + 48; d = rms(vt[i:j]) - rms(rt[i:j]); worst = min(worst, d); c = [q for q in cut.VOICE if q[0] == f and q[1] == a0][0]; print(f'  {i / SR:6.2f}-{j / SR:5.2f} voice {d:+5.1f} dB over the rest (extra -{extra[(i + j) // 2]:.1f})  ' + ' '.join(w for w, s0, e0, pr in H[f'vo/{f}.wav'] if c[1] <= (s0 + e0) / 2 <= c[2]))
    print('weakest phrase', round(worst, 1), 'dB')
    return VO, X, e, y
if __name__ == '__main__':
    todo = sys.argv[1:]; t0 = time.time()
    if 'mus' in todo: music([q for q in todo if len(q) == 1] or list('ABCDEFGHIJK'))
    if 'fx' in todo: np.save(O + 'fx.npy', effects().astype(np.float32)); print('effects', round(time.time() - t0), 's', flush=True)
    if 'mix' in todo: mix('stems' in todo)
