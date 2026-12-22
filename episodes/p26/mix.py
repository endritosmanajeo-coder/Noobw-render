# THE LAST 3 WORDS mix: voice (engine voice chain) + score (smooth duck) + foley/SFX, with a sound on EVERY transition -> build/mix.wav
import json, sys, numpy as np, soundfile as sf, subprocess, scipy.signal as ss
sys.path.insert(0, '/home/claude/noobw-render')
from engine.audiomix import voice_chain, duck, stereo_bed, balance
SR = 44100; A = '/home/claude/assets/audio/'; TM = json.load(open('/home/claude/p26/build/timing.json')); LN = TM['lines']; END = TM['end']
CU = json.load(open('/home/claude/p26/build/cuts.json')); FB = CU['fb']; NM = CU['names']; TR = json.load(open('/home/claude/p26/episode.json')).get('transitions', {})
def L(i): return LN[f'{i:02d}'][0]
def ST(name): return FB[NM.index(name)] / 24
def SD(name): i = NM.index(name); return (FB[i + 1] - FB[i]) / 24
N = int(END * SR) + SR; rng = np.random.default_rng(21)
voice, _ = sf.read('/home/claude/p26/build/voice.wav'); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]; voice = voice_chain(voice, SR)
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
# bed: winter wind all along; fire roar + crackle while it burns; morning birds
TT = np.arange(N) / SR
air = bp(rng.normal(0, 1, N), 300, 2400) * 0.02; sfx += stereo_bed(air, SR)
for k in range(10): s('ding', ST('s01') + rng.uniform(0, ST('s06') - ST('s01')), 0.02, pan=rng.uniform(-0.8, 0.8), dur=0.12)
s('glass', 0.05, 0.35); s('sting', 0.3, 0.25)
for k in range(5): s('steps', ST('s01') + 0.3 + k * 0.38, 0.06, dur=0.15)
s('whoosh', ST('s02') + 0.1, 0.12); s('drone', ST('s04'), 0.12, dur=SD('s04') + SD('s05'))
for k in range(7): s('scratch', ST('s06') + 0.15 + k * 0.22, 0.07, dur=0.18)
s('whoosh2', ST('s07'), 0.22); s('flap', ST('s07') + 0.1, 0.2, dur=0.6); s('thud', ST('s08') + 0.4, 0.2, dur=0.3)
s('snap', ST('s09') + 0.02, 0.4); put(whisper(1.3, 0.15), ST('s09') + 0.3, 1.0); s('groan', ST('s09') + 0.5, 0.08, dur=0.9)
s('heartbeat', ST('s10'), 0.32); s('glass', ST('s11') + 0.3 * SD('s11'), 0.3); s('riser', ST('s11'), 0.15, dur=SD('s11'))
s('crash', ST('s12'), 0.25, dur=0.8); s('swoop', ST('s12'), 0.2); s('spin', ST('s13') + 0.45 * SD('s13'), 0.2, dur=0.5); s('shine', ST('s13') + 0.45 * SD('s13'), 0.25)
for k in range(5): s('steps', ST('s14') + 0.2 + k * 0.36, 0.06, dur=0.15)
put(whisper(1.0, 0.12), ST('s16') + 0.2, 1.0); s('thud', ST('s16') + 0.3, 0.2, dur=0.2)
s('sting', ST('s17') + 0.6 * SD('s17'), 0.18)
KIND = {'whip': 'whoosh', 'spin': 'swoop', 'zoom': 'whoosh2', 'glitch': None, 'flash': 'sting', 'wipe': 'whoosh', 'dip': 'whoosh2', 'match': 'swoop'}
for nm, kind in TR.items():
    if nm not in NM: continue
    t_ = ST(nm)
    if kind == 'glitch': put(glitch(), t_ - 0.05, 1.0)
    elif KIND.get(kind): s(KIND[kind], t_ - 0.14, 0.16, dur=0.45)
SC_, _ = sf.read('/home/claude/p26/build/score.wav'); SC_ = np.pad(SC_, ((0, max(0, N - len(SC_))), (0, 0)))[:N]
g = duck(voice, SR, depth_db=-9.0)
import os; MG = float(os.environ.get('MUSIC', '1'))   # MUSIC=0 -> voice + effects only (for adding a trending song in the YouTube app)
mix = np.stack([voice, voice], 1) * 1.0 + sfx * 0.6 + SC_ * 0.3 * MG * g[:, None]; mix /= max(1.0, np.abs(mix).max() / 0.97)
sf.write('/home/claude/p26/build/mix.wav' if MG else '/home/claude/p26/build/mix_voiceonly.wav', mix.astype(np.float32), SR)
b = balance(mix, SR, TM); print('mix ok', round(len(mix) / SR, 2), 'voice vs bed dB', round(b['diff_db'], 1))
