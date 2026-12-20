# THE MOON HAS A FACE mix (stereo): voice (engine voice chain) + score (smooth sidechain duck) + SFX/foley -> build/mix.wav
import json, sys, numpy as np, soundfile as sf, subprocess, scipy.signal as ss
sys.path.insert(0, '/home/claude/noobw-render')
from engine.audiomix import voice_chain, duck, stereo_bed, balance
SR = 44100; A = '/home/claude/assets/audio/'; TM = json.load(open('/home/claude/p18/build/timing.json')); LN = TM['lines']; END = TM['end']
CU = json.load(open('/home/claude/p18/build/cuts.json')); FB = CU['fb']; NM = CU['names']
def L(i): return LN[f'{i:02d}'][0]
def ST(name): return FB[NM.index(name)] / 24
def SD(name): i = NM.index(name); return (FB[i + 1] - FB[i]) / 24
def WT(word, after=0.0):
    for w, t0, t1, who in TM['words']:
        if t0 >= after and w.lower().strip('.,!?') == word: return t0
    return after
N = int(END * SR) + SR; rng = np.random.default_rng(4)
voice, _ = sf.read('/home/claude/p18/build/voice.wav'); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]; voice = voice_chain(voice, SR)
sfx = np.zeros((N, 2))
def put(a, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    a = a[:N - i] * g
    if a.ndim == 1: sfx[i:i + len(a), 0] += a * (1 - max(0, pan)); sfx[i:i + len(a), 1] += a * (1 + min(0, pan))
    else: sfx[i:i + len(a)] += a
def load(name):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', A + name + '.wav', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
def s(name, t, g=0.4, pan=0.0, dur=None):
    a = load(name)
    if dur: a = a[:int(dur * SR)].copy(); a[-min(2205, len(a)):] *= np.linspace(1, 0, min(2205, len(a)))
    put(a, t, g, pan)
def bp(x, lo, hi): b, a = ss.butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return ss.lfilter(b, a, x)
def lp(x, fc): b, a = ss.butter(2, fc / (SR / 2)); return ss.lfilter(b, a, x)
def slam(g=0.5):                                                       # wooden shutter slam
    n = int(0.22 * SR); t = np.arange(n) / SR; y = lp(rng.normal(0, 1, n), 1800) * np.exp(-t * 28) + np.sin(2 * np.pi * 110 * t) * np.exp(-t * 22) * 0.8
    return y / np.abs(y).max() * g
def crickets_bed():
    x = np.zeros(N); t = 0.0
    while t < END:
        n = int(0.05 * SR); tt = np.arange(n) / SR; ch = np.sin(2 * np.pi * 4200 * tt) * (np.sin(2 * np.pi * 60 * tt) > 0) * np.exp(-tt * 30)
        for k in range(3):
            i = int((t + k * 0.06) * SR)
            if i + n < N: x[i:i + n] += ch * rng.uniform(0.3, 1)
        t += rng.uniform(0.5, 1.1)
    return x
night_mask = (np.arange(N) / SR < ST('s08')).astype(float)
bed = stereo_bed(crickets_bed() * 0.035 * night_mask + lp(rng.normal(0, 1, N), 400) * 0.03 * night_mask, SR); sfx += bed
# hook: eyes snap open (sting + snap), heartbeat under the stare
s('snap', 0.33, 0.35); s('sting', 0.30, 0.25); s('heartbeat', ST('s01b'), 0.35)
# the rule: shutters slam down the street, left/right
for row in range(9):                                                  # matches the shutter wave in shots.py (far -> near, elastic)
    for side, off, pan in (('L', 0.0, -0.6), ('R', 0.06, 0.6)):
        tt = ST('s02') + 0.25 + (8 - row) * 0.19 + off + 0.2
        if tt < ST('s03'): put(slam((0.18 + 0.03 * row) * rng.uniform(0.8, 1)), tt, 1.0, pan)
# wink: a bright 'shine' twinkle that turns wrong
s('shine', WT('winked', L(4)) + 0.05, 0.35); s('drone', ST('s04b'), 0.22, dur=2.5)
# float: whoosh + groan of wind as people lift off
s('swoop', ST('s05') + 0.2, 0.3); s('groan', ST('s05') + 0.6, 0.18, dur=2.5)
# gran: shutters rattling
for k in range(6): put(slam(0.1), ST('s06') + 0.2 + k * 0.33, 1.0, -0.3)
# pull inside: footsteps, door slam
st = load('steps'); put(st[:int(min(SD('s07'), 2.0) * SR)], ST('s07') + 0.2, 0.35)
put(slam(0.7), ST('s08') - 0.12, 1.0, 0.0); s('thud', ST('s08') - 0.12, 0.4)
# morning: birds-ish ding sparkle, then the grin turn = scratch + sting
s('hoot', ST('s08') + 0.1, 0.12); s('scratch', ST('s08') + 0.55 * SD('s08'), 0.25); s('sting', ST('s08') + 0.55 * SD('s08') + 0.02, 0.3)
for fb in FB[1:-1]: s('whoosh', fb / 24 - 0.14, 0.1, dur=0.4)
s('whoosh2', ST('s01b') - 0.05, 0.22, dur=0.5); s('sting', ST('s01b') + 0.25, 0.18)                       # crash zoom into the eyes
tt6 = WT('takes', L(6)); s('sting', tt6 - 0.02, 0.2); s('whoosh', tt6 - 0.12, 0.15, dur=0.3)                  # Gran snap zoom
for k in range(6): s('click', ST('s08') + 0.5 * SD('s08') + k * 0.07, 0.25, pan=-0.5 + 0.2 * k)               # heads swivel: dry clicks
s('swoop', ST('s09') + 0.55 * SD('s09') - 0.1, 0.3)                                                           # whip-tilt up to the moon
s('riser', ST('s05'), 0.12, dur=SD('s05'))
SC_, _ = sf.read('/home/claude/p18/build/score.wav'); SC_ = np.pad(SC_, ((0, max(0, N - len(SC_))), (0, 0)))[:N]
g = duck(voice, SR, depth_db=-9.0)
mix = np.stack([voice, voice], 1) * 1.0 + sfx * 0.8 + SC_ * 0.26 * g[:, None]; mix /= max(1.0, np.abs(mix).max() / 0.97)
sf.write('/home/claude/p18/build/mix.wav', mix.astype(np.float32), SR)
b = balance(mix, SR, TM); print('mix ok', round(len(mix) / SR, 2), 'voice vs bed dB', round(b['diff_db'], 1))
