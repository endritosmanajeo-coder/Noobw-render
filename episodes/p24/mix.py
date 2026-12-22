# THE LAST 3 WORDS mix: voice (engine voice chain) + score (smooth duck) + foley/SFX, with a sound on EVERY transition -> build/mix.wav
import json, sys, numpy as np, soundfile as sf, subprocess, scipy.signal as ss
sys.path.insert(0, '/home/claude/noobw-render')
from engine.audiomix import voice_chain, duck, stereo_bed, balance
SR = 44100; A = '/home/claude/assets/audio/'; TM = json.load(open('/home/claude/p24/build/timing.json')); LN = TM['lines']; END = TM['end']
CU = json.load(open('/home/claude/p24/build/cuts.json')); FB = CU['fb']; NM = CU['names']; TR = json.load(open('/home/claude/p24/episode.json')).get('transitions', {})
def L(i): return LN[f'{i:02d}'][0]
def ST(name): return FB[NM.index(name)] / 24
def SD(name): i = NM.index(name); return (FB[i + 1] - FB[i]) / 24
N = int(END * SR) + SR; rng = np.random.default_rng(21)
voice, _ = sf.read('/home/claude/p24/build/voice.wav'); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]; voice = voice_chain(voice, SR)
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
RK = {'c00': 1.0, 's01': 0.3, 's02': 0.3, 's03': 0.9, 's04': 0.4, 's05': 0.15, 's06': 0.15, 's07': 0.2, 's08': 0.15, 's09': 0.15, 's10': 0.15, 's11': 0.15, 's12': 0.05,
      's13': 1.0, 's14': 1.0, 's15': 1.0, 's16': 1.0, 's17': 1.0, 's18': 1.0, 's19': 0.8, 's20': 0.5, 's21': 0.3, 's22': 0.1, 's23': 0.0, 's24': 0.0, 's25': 0.05, 's26': 1.0}
env = np.zeros(N)
for nm_, k_ in RK.items():
    if nm_ in NM: env[int(ST(nm_) * SR):int((ST(nm_) + SD(nm_)) * SR)] = k_
env = np.convolve(env, np.ones(8820) / 8820, 'same')
rainbed = bp(rng.normal(0, 1, N), 900, 9000) * env * 0.07 + bp(rng.normal(0, 1, N), 120, 700) * env * 0.035; sfx += stereo_bed(rainbed, SR)
for k in range(int(40 * 1)):
    t_ = rng.uniform(0, ST('s26') + 1); s('drop', t_, 0.04 * (0.3 + 0.7 * np.interp(t_, TT, env)), pan=rng.uniform(-0.8, 0.8), dur=0.2)
s('rumble', 0.05, 0.35); s('sting', 0.3, 0.2)
s('pop', ST('s02') + 0.42 * SD('s02'), 0.3, dur=0.3); s('spray', ST('s02') + 0.45 * SD('s02'), 0.25, dur=0.5)
for k in range(4): s('steps', ST('s03') + 0.2 + k * 0.4, 0.07, dur=0.15)
s('whoosh', ST('s05'), 0.2); s('glass', ST('s05') + 0.4, 0.1, dur=0.3); s('drone', ST('s06'), 0.15, dur=SD('s06'))
for k in range(5): s('steps', ST('s07') + 0.15 + k * 0.36, 0.08, dur=0.15)
for k in range(6): s('scratch', ST('s10') + k * 0.35, 0.07, dur=0.25)
s('snap', ST('s12') + 0.02, 0.4); s('rumble', ST('s12') + 0.3 * SD('s12'), 0.3); s('groan', ST('s12') + 0.4 * SD('s12'), 0.12, dur=0.8)
s('rumble', ST('s13') + 0.05, 0.45); s('whoosh2', ST('s13'), 0.3)
s('heartbeat', ST('s15'), 0.3)
for nm_ in ('s16', 's17', 's18'): s('spray', ST(nm_) + 0.45 * SD(nm_), 0.3, dur=0.6)
put(whisper(1.2, 0.12), ST('s19') + 0.2, 1.0)
for k in range(5): s('scratch', ST('s20') + 0.1 + k * 0.3, 0.12, dur=0.25)
s('shine', ST('s20') + 0.3, 0.25); s('shine', ST('s23') + 0.05, 0.35); s('riser', ST('s22'), 0.12, dur=SD('s22'))
s('ding', ST('s24') + 0.0, 0.03); s('swoop', ST('s25'), 0.15)
KIND = {'whip': 'whoosh', 'spin': 'swoop', 'zoom': 'whoosh2', 'glitch': None, 'flash': 'sting', 'wipe': 'whoosh', 'dip': 'whoosh2', 'match': 'swoop'}
for nm, kind in TR.items():
    if nm not in NM: continue
    t_ = ST(nm)
    if kind == 'glitch': put(glitch(), t_ - 0.05, 1.0)
    elif KIND.get(kind): s(KIND[kind], t_ - 0.14, 0.16, dur=0.45)
SC_, _ = sf.read('/home/claude/p24/build/score.wav'); SC_ = np.pad(SC_, ((0, max(0, N - len(SC_))), (0, 0)))[:N]
g = duck(voice, SR, depth_db=-9.0)
mix = np.stack([voice, voice], 1) * 1.0 + sfx * 0.6 + SC_ * 0.3 * g[:, None]; mix /= max(1.0, np.abs(mix).max() / 0.97)
sf.write('/home/claude/p24/build/mix.wav', mix.astype(np.float32), SR)
b = balance(mix, SR, TM); print('mix ok', round(len(mix) / SR, 2), 'voice vs bed dB', round(b['diff_db'], 1))
