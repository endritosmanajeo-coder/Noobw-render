# orch.py - a small sampler for REAL recorded orchestra samples: VSCO 2 Community Edition by Versilian Studios
# (Sam Gossner / Simon Dalzell, CC0 - free for any use; credit appreciated). Samples live in noobw-render/assets/orch
# as FLAC named by MIDI note (imported by upgrade-tests/orch_import.py, with a measured pitch/level index).
#
#   from orch import Score
#   S = Score(dur=20)
#   S.note('vln_sus', t=1.0, midi=74, dur=1.2, vel=0.6, att=0.12, legato=True)
#   S.expr('vln_sus', [(0, 0.6), (4, 1.0), (8, 0.5)])        # crescendo / diminuendo curve for a whole section
#   mix = S.render(verb=0.32)                                # float32 stereo at 44.1 kHz
#
# Instruments: vln_sus vla_sus vc_sus cb_sus (sustained, vibrato) - vln_trem vc_trem (tremolo) - vln_pizz - harp - piano
# Since 22 Dec: hrn_sus/_stac (C2-C4), tbn_sus/_stac (A#1-F4), tpt_sus/_stac (F3-C6), tuba_sus (A#1-A#3), bsn_stac, cl_stac, fl_sus, glock, xylo  +  hit('timp'|'timp_roll'|'crash'|'susp'|'snare'|'march'|'bass'|'gong'|'tri', k)   (upgrade-tests/orch_import2.py)
import numpy as np, soundfile as sf, soxr, json, os, scipy.signal as ss
SR = 44100
ROOT = os.environ.get('ORCH_ROOT', '/home/claude/noobw-render/assets/orch')
SUSTAINED = {'vln_sus', 'vla_sus', 'vc_sus', 'cb_sus', 'vln_trem', 'vc_trem', 'hrn_sus', 'tbn_sus', 'tpt_sus', 'tuba_sus', 'fl_sus'}
# orchestral seating, left (-1) to right (+1), and a mix level per section
PAN = {'vln_sus': -0.45, 'vln_trem': -0.45, 'vln_pizz': -0.35, 'vla_sus': -0.1, 'vc_sus': 0.3, 'vc_trem': 0.3, 'cb_sus': 0.45, 'harp': -0.6, 'piano': 0.05,
       'hrn_sus': -0.25, 'hrn_stac': -0.25, 'tbn_sus': 0.35, 'tbn_stac': 0.35, 'tpt_sus': 0.15, 'tpt_stac': 0.15, 'tuba_sus': 0.4, 'bsn_stac': 0.15, 'cl_stac': -0.05, 'fl_sus': -0.12, 'glock': -0.5, 'xylo': 0.5}
LEVEL = {'vln_sus': 1.0, 'vla_sus': 0.8, 'vc_sus': 0.9, 'cb_sus': 0.75, 'vln_trem': 0.8, 'vc_trem': 0.85, 'vln_pizz': 0.9, 'harp': 0.9, 'piano': 1.5,
         'hrn_sus': 0.473, 'hrn_stac': 0.487, 'tbn_sus': 3.027, 'tbn_stac': 1.140, 'tpt_sus': 0.245, 'tpt_stac': 0.846, 'tuba_sus': 1.193, 'bsn_stac': 0.370, 'cl_stac': 0.322, 'fl_sus': 0.411, 'glock': 2.806, 'xylo': 0.364}
_I, _C = None, {}

def index():
    global _I
    if _I is None:
        _I = json.load(open(f'{ROOT}/index.json'))
        for k, rows in _I.items():                                         # drop samples whose measured pitch is far off (except the
            if k != 'piano':                                               # piano, whose high notes are stretch-tuned on purpose)
                _I[k] = [r for r in rows if r['cents'] is None or abs(r['cents']) <= 30]
    return _I

def _load(f):
    if f not in _C: _C[f] = sf.read(f'{ROOT}/{f}', dtype='float32')[0]
    return _C[f]

def _layers(inst):
    rows = index()[inst]; L = sorted(set(r['layer'] for r in rows))
    return L, {l: float(np.mean([r['rms'] for r in rows if r['layer'] == l and r['rms'] > 1e-4] or [1e-3])) for l in L}

def pick(inst, midi, vel, rr=0):
    rows = index()[inst]; L, _ = _layers(inst)
    if inst == 'harp': cand = rows                                         # harp: one sample per note, layers differ by note
    else:
        lay = L[min(len(L) - 1, int(vel * len(L)))]; cand = [r for r in rows if r['layer'] == lay]
        if not cand or min(abs(r['midi'] - midi) for r in cand) > 3: cand = rows
    d = min(abs(r['midi'] - midi) for r in cand)
    near = sorted([r for r in cand if abs(r['midi'] - midi) == d], key=lambda r: (r['midi'] < midi, r['rr'], r['file']))
    return near[rr % len(near)]

def _extend(x, n, seed):
    """Make a sustained sample longer by crossfading fresh chunks of its middle (keeps the vibrato alive, no audible loop)."""
    r = np.random.default_rng(seed); a0, a1 = int(len(x) * 0.3), int(len(x) * 0.85); xf = int(0.3 * SR)
    out = x[:a1].copy(); w = np.sin(np.linspace(0, np.pi / 2, xf))[:, None]
    while len(out) < n:
        k = a0 + int(r.integers(0, max(1, (a1 - a0) // 3))); ch = x[k:a1]
        out[-xf:] = out[-xf:] * w[::-1] + ch[:xf] * w; out = np.concatenate([out, ch[xf:]])
    return out

def note_audio(inst, midi, dur, vel=0.7, att=0.0, rel=None, rr=0, skip=0.0, seed=0):
    """One note as stereo audio: the nearest real sample, re-pitched, with a dynamics layer and level that follow vel (0-1)."""
    r = pick(inst, midi, vel, rr); x = _load(r['file']); L, lr = _layers(inst)
    corr = 0.0 if inst in ('piano', 'vln_pizz') or r['cents'] is None else r['cents'] / 100
    ratio = 2 ** ((midi - r['midi'] - corr) / 12)
    rel = rel if rel is not None else (0.35 if inst in SUSTAINED else 0.25)
    if inst not in SUSTAINED: dur = min(dur, len(x) / SR / ratio)           # a plucked or struck note simply rings out
    need = int((dur + rel + skip + 0.05) * SR * ratio) + 64
    if inst in SUSTAINED and need > len(x): x = _extend(x, need, seed)
    x = x[int(skip * SR * ratio):need]
    y = soxr.resample(x, SR * ratio, SR); n = int((dur + rel) * SR); y = np.pad(y, ((0, max(0, n - len(y))), (0, 0)))[:n]
    env = np.ones(n, np.float32)
    a = int(att * SR)
    if a > 1: env[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    s = int(dur * SR)
    if s < n: env[s:] *= np.cos(np.linspace(0, np.pi / 2, n - s)) ** 2
    ref = max(lr.values()); target = ref * 10 ** ((vel - 1) * 24 / 20)    # vel 1 = loudest layer's level, vel 0.5 = -12 dB
    g = target / max(lr.get(r['layer'], ref), 1e-4)
    return (y * env[:, None] * g).astype(np.float32)

_H = None
TIMP = {0: 89.5, 1: 90.2, 2: 120.3, 3: 120.3, 4: 120.6, 5: 120.6, 6: 140.9, 7: 140.9, 8: 141.7, 9: 141.3}      # the drum's own note; the tuner hears its fifth
def hit(name, k=0, midi=None, speed=1.0, vel=1.0, secs=None):
    """A real drum or cymbal as stereo audio, loudest sample = vel. midi (timpani only): tuned to that note."""
    global _H
    if _H is None: _H = json.load(open(f'{ROOT}/hits.json'))
    rows = _H[name]
    if name == 'timp' and midi is not None: f = 440 * 2 ** ((midi - 69) / 12); c = sorted(TIMP, key=lambda i: (abs(np.log2(TIMP[i] / f)) > .04 and abs(np.log2(TIMP[i] / f)), i)); near = [i for i in c if abs(np.log2(TIMP[i] / f)) < abs(np.log2(TIMP[c[0]] / f)) + .02]; i = near[k % len(near)]; speed = f / TIMP[i]
    else: i = k % len(rows)
    x = _load(rows[i]['file']); y = soxr.resample(x, SR * speed, SR) if abs(speed - 1) > 1e-3 else x.copy()
    if secs: n = min(len(y), int(secs * SR)); y = y[:n]; q = min(n, int(.08 * SR)); y[-q:] *= np.cos(np.linspace(0, np.pi / 2, q))[:, None] ** 2
    return y / (np.abs(y).max() + 1e-9) * vel

class Score:
    def __init__(self, dur, seed=7):
        self.n = int(dur * SR); self.bus = {}; self.curves = {}; self.rng = np.random.default_rng(seed); self.rr = {}
    def note(self, inst, t, midi, dur, vel=0.7, att=None, rel=None, legato=False, human=0.008):
        """legato=True: the note starts past the bow attack with a soft fade-in, so a melody sings instead of re-bowing each note."""
        k = (inst, midi); self.rr[k] = self.rr.get(k, -1) + 1
        att = att if att is not None else (0.09 if legato else (0.02 if inst in SUSTAINED else 0.0))
        t = t + float(self.rng.normal(0, human)); vel = float(np.clip(vel + self.rng.normal(0, 0.03), 0.02, 1))
        y = note_audio(inst, midi, dur + (0.08 if legato else 0), vel, att, rel, self.rr[k], skip=0.12 if legato else 0.0, seed=int(self.rng.integers(1 << 30)))
        b = self.bus.setdefault(inst, np.zeros((self.n, 2), np.float32)); i = max(0, int(t * SR)); m = min(len(y), self.n - i)
        if m > 0: b[i:i + m] += y[:m]
    def chord(self, inst, t, notes, dur, vel=0.6, **kw):
        for k, m in enumerate(notes): self.note(inst, t, m, dur, vel, **kw)
    def arp(self, inst, t, notes, step, dur, vel=0.6, **kw):
        for k, m in enumerate(notes): self.note(inst, t + k * step, m, dur, vel, **kw)
    def expr(self, inst, pts):
        """A volume curve for a section over time: [(time, level), ...], level 1 = as played."""
        self.curves[inst] = pts
    def render(self, verb=0.3, verb_secs=2.6, bright=1.0, comp=True):
        T = np.arange(self.n) / SR; dry = np.zeros((self.n, 2), np.float32)
        for inst, b in self.bus.items():
            if inst in self.curves:
                p = self.curves[inst]; b = b * np.interp(T, [q[0] for q in p], [q[1] for q in p])[:, None]
            pan = PAN.get(inst, 0); gl, gr = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
            mono = b.mean(1); side = (b[:, 0] - b[:, 1]) * 0.5                    # keep the recording's own width, then place it
            dry[:, 0] += (mono * gl * 1.41 + side * 0.7) * LEVEL.get(inst, 1); dry[:, 1] += (mono * gr * 1.41 - side * 0.7) * LEVEL.get(inst, 1)
        y = mix_hall(dry, verb, verb_secs, bright)
        return bus_comp(y) if comp else y

_IR = {}
def hall_ir(secs=2.6, seed=11):
    """A synthetic concert-hall impulse response: early reflections + a stereo tail whose highs die faster than its lows."""
    k = (secs, seed)
    if k in _IR: return _IR[k]
    r = np.random.default_rng(seed); n = int(secs * SR); t = np.arange(n) / SR; ir = np.zeros((n, 2))
    for c in range(2):
        noise = r.normal(0, 1, n)
        lo = ss.lfilter(*ss.butter(2, 1200 / (SR / 2)), noise) * np.exp(-t * 6.9 / secs)
        hi = ss.lfilter(*ss.butter(2, 1200 / (SR / 2), 'high'), noise) * np.exp(-t * 6.9 / (secs * 0.45))
        ir[:, c] = (lo + hi * 0.6) * np.clip(t / 0.02, 0, 1)                # a short gap before the tail = sense of a big room
        for d, g in ((0.011, 0.5), (0.017, 0.4), (0.023 + 0.004 * c, 0.35), (0.031, 0.3), (0.043 - 0.003 * c, 0.25), (0.057, 0.2)):
            ir[int(d * SR), c] += g * (1 if r.random() > 0.5 else -1) * 3
    ir /= np.sqrt((ir ** 2).sum(0, keepdims=True)); _IR[k] = ir.astype(np.float32); return _IR[k]

def mix_hall(dry, wet=0.3, secs=2.6, bright=1.0):
    ir = hall_ir(secs); out = np.stack([ss.oaconvolve(dry[:, c], ir[:, c])[:len(dry)] for c in range(2)], 1)
    y = dry * (1 - wet * 0.5) + out * wet * 1.6
    if bright != 1.0: y = ss.lfilter(*ss.butter(1, min(0.99, 9000 * bright / (SR / 2))), y, axis=0)
    return y.astype(np.float32)

def bus_comp(y, ratio=2.5, att=0.03, rel=0.3, pct=60):
    """Gentle music-bus compression so quiet build-ups still read on a phone speaker: the loudest 40% is squeezed 2.5:1."""
    hop = 256; n = len(y) // hop; fr = np.sqrt((y[:n * hop] ** 2).mean(1).reshape(n, hop).mean(1)) + 1e-9; db = 20 * np.log10(fr)
    th = np.percentile(db[db > db.max() - 50], pct); want = -np.maximum(0, db - th) * (1 - 1 / ratio)
    a, r = np.exp(-hop / (att * SR)), np.exp(-hop / (rel * SR)); g = np.zeros(n); cur = 0.0
    for i in range(n):
        k = a if want[i] < cur else r; cur = k * cur + (1 - k) * want[i]; g[i] = cur
    G = 10 ** (np.interp(np.arange(len(y)), np.arange(n) * hop + hop / 2, g) / 20)
    return (y * G[:, None]).astype(np.float32)

def credit():
    return 'Strings, harp & piano: VSCO 2 Community Edition by Versilian Studios (CC0)'
