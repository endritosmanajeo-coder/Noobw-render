# THE 25TH DOOR mix: voice (engine voice chain) + score (smooth duck) + foley/SFX, with a sound on EVERY transition -> build/mix.wav
import json, sys, numpy as np, soundfile as sf, subprocess, scipy.signal as ss
sys.path.insert(0, '/home/claude/noobw-render')
from engine.audiomix import voice_chain, duck, stereo_bed, balance
SR = 44100; A = '/home/claude/assets/audio/'; TM = json.load(open('/home/claude/p19/build/timing.json')); LN = TM['lines']; END = TM['end']
CU = json.load(open('/home/claude/p19/build/cuts.json')); FB = CU['fb']; NM = CU['names']; TR = json.load(open('/home/claude/p19/episode.json')).get('transitions', {})
def L(i): return LN[f'{i:02d}'][0]
def ST(name): return FB[NM.index(name)] / 24
def SD(name): i = NM.index(name); return (FB[i + 1] - FB[i]) / 24
N = int(END * SR) + SR; rng = np.random.default_rng(21)
voice, _ = sf.read('/home/claude/p19/build/voice.wav'); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]; voice = voice_chain(voice, SR)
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
def knock(g=0.6):                                                      # knuckle on cardboard, from inside
    n = int(0.16 * SR); t = np.arange(n) / SR; y = lp(rng.normal(0, 1, n), 900) * np.exp(-t * 40) + np.sin(2 * np.pi * 140 * t) * np.exp(-t * 35); return y / np.abs(y).max() * g
def scratch(dur=1.2, g=0.3):
    n = int(dur * SR); t = np.arange(n) / SR; x = bp(rng.normal(0, 1, n), 2000, 7000) * (0.4 + 0.6 * (np.sin(2 * np.pi * 7 * t) > 0.2)) * np.sin(np.pi * t / dur); return x / np.abs(x).max() * g
def creak(dur=1.2, g=0.3):
    n = int(dur * SR); t = np.arange(n) / SR; f = 90 + 40 * np.sin(t * 4.1)
    y = ss.sawtooth(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.abs(np.sin(t * 19))); y = bp(y, 250, 2400) * np.sin(np.pi * t / dur); return y / np.abs(y).max() * g
def whisper(dur=1.6, g=0.25):
    n = int(dur * SR); t = np.arange(n) / SR; x = bp(rng.normal(0, 1, n), 1200, 5000) * (0.5 + 0.5 * np.sin(2 * np.pi * 3.3 * t) ** 2) * np.sin(np.pi * t / dur); return x / np.abs(x).max() * g
def glitch(g=0.35):
    n = int(0.25 * SR); x = np.sign(np.sin(2 * np.pi * rng.uniform(300, 900) * np.arange(n) / SR)) * (rng.random(n) < 0.6) * np.repeat(rng.random(n // 400 + 1) > 0.4, 400)[:n]; return lp(x, 6000) * g
# room tone: fire crackle + clock
fire = np.zeros(N)
for _ in range(int(END * 9)):
    i = int(rng.uniform(0, END) * SR); n = int(0.01 * SR)
    if i + n < N: fire[i:i + n] += rng.normal(0, 1, n) * np.exp(-np.arange(n) / 80) * rng.uniform(0.2, 1)
fire = bp(fire, 800, 6000) * 0.05; gone = np.arange(N) / SR < ST('s08'); sfx += stereo_bed(fire * gone, SR)
for t_ in np.arange(0.5, ST('s08'), 1.0): s('tick', t_, 0.06, pan=0.4, dur=0.08)
# HOOK: knock-knock from inside, cardboard creak as the fingers curl out, sting + snap when the eye opens
put(knock(), 0.0, 0.6, -0.1); put(knock(), 0.18, 0.5, -0.1); put(creak(0.8, 0.35), 0.1); s('snap', 0.33, 0.35); s('sting', 0.30, 0.25)
# beats
s('heartbeat', ST('s01'), 0.3); s('flap', ST('s02') + 0.1, 0.25, dur=0.4)
for k in range(9): put(scratch(0.09, 0.12), ST('s02') + 0.25 + k * 0.18)  # pen scribbling the note
s('ding', ST('s03') + 0.3, 0.12); s('bonk', ST('s03b') + 0.05, 0.2)                                               # tooth comedy
s('shine', ST('s04a') + 0.25, 0.3); s('click', ST('s04b') + 0.2, 0.3)                                              # key glint, photo
s('drone', ST('s04c'), 0.2, dur=2.0)
for k, nm in enumerate(('s05a', 's05b', 's05c')): put(creak(0.7, 0.25 + 0.1 * k), ST(nm) + 0.05); put(scratch(0.6, 0.12 + 0.06 * k), ST(nm) + 0.3)
put(whisper(SD('s06'), 0.22), ST('s06') + 0.1, 1.0, -0.4)
s('heartbeat', ST('s07a'), 0.45); s('drone', ST('s07c'), 0.25, dur=2.5); s('riser', ST('s07c'), 0.2, dur=SD('s07c'))
s('choir', ST('s08') - 0.05, 0.2, dur=3.0)
for k in range(5): put(knock(0.35), ST('s09') + 0.1 + k * 0.22, 1.0, 0.3)                                        # Pip pounding
s('rumble', ST('s10'), 0.25, dur=SD('s10')); put(creak(1.4, 0.45), ST('s10') + 0.05)
# a sound on EVERY transition
KIND = {'whip': 'whoosh', 'spin': 'swoop', 'zoom': 'whoosh2', 'glitch': None, 'flash': 'sting', 'wipe': 'whoosh', 'dip': 'whoosh2', 'match': 'swoop'}
for nm, kind in TR.items():
    if nm not in NM: continue
    t_ = ST(nm)
    if kind == 'glitch': put(glitch(), t_ - 0.05, 1.0)
    elif KIND.get(kind): s(KIND[kind], t_ - 0.14, 0.16, dur=0.45)
SC_, _ = sf.read('/home/claude/p19/build/score.wav'); SC_ = np.pad(SC_, ((0, max(0, N - len(SC_))), (0, 0)))[:N]
g = duck(voice, SR, depth_db=-9.0)
mix = np.stack([voice, voice], 1) * 1.0 + sfx * 0.8 + SC_ * 0.24 * g[:, None]; mix /= max(1.0, np.abs(mix).max() / 0.97)
sf.write('/home/claude/p19/build/mix.wav', mix.astype(np.float32), SR)
b = balance(mix, SR, TM); print('mix ok', round(len(mix) / SR, 2), 'voice vs bed dB', round(b['diff_db'], 1))
