# THE MAILMAN FROM TOMORROW mix (stereo): voice + score + new foley (door knocks, mail-slot clacks, paper, pen, clock, wind) + library SFX. -> build/mix.wav
import json, numpy as np, soundfile as sf, subprocess, scipy.signal as ss
SR = 44100; A = '/home/claude/assets/audio/'; TM = json.load(open('/home/claude/p16/build/timing.json')); LN = TM['lines']; END = TM['end']
CU = json.load(open('/home/claude/p16/build/cuts.json')); FB = CU['fb']
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
def ST(i): return FB[i] / 24
N = int(END * SR) + SR; rng = np.random.default_rng(4)
voice, _ = sf.read('/home/claude/p16/build/voice.wav'); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
sfx = np.zeros((N, 2))
def put(a, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    a = a[:N - i] * g; sfx[i:i + len(a), 0] += a * (1 - max(0, pan)); sfx[i:i + len(a), 1] += a * (1 + min(0, pan))
def load(name):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', A + name + '.wav', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
def s(name, t, g=0.4, pan=0.0, dur=None):
    a = load(name)
    if dur: a = a[:int(dur * SR)]; a[-min(2205, len(a)):] *= np.linspace(1, 0, min(2205, len(a)))
    put(a, t, g, pan)
def bp(x, lo, hi): b, a = ss.butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return ss.lfilter(b, a, x)
def lp(x, fc): b, a = ss.butter(2, fc / (SR / 2)); return ss.lfilter(b, a, x)
def rip(dur=0.35):
    n = int(dur * SR); t = np.arange(n) / SR; x = rng.normal(0, 1, n); cr = (rng.random(n) < 0.004).astype(float); cr = np.convolve(cr, np.exp(-np.arange(300) / 40), 'same')
    y = bp(x, 900, 7500) * (0.35 + 1.6 * cr) * np.minimum(1, t / 0.01) * np.exp(-t * (2.0 / dur)); return y / (np.abs(y).max() + 1e-9)
def crunch():
    n = int(0.13 * SR); t = np.arange(n) / SR; y = lp(rng.normal(0, 1, n), 2600) * np.exp(-t * 32) * (1 + (rng.random(n) < 0.02) * 3); return y / (np.abs(y).max() + 1e-9)
def steps(t0, t1, every=0.27, g=0.22):
    t = t0; k = 0
    while t < t1: put(crunch(), t, g * rng.uniform(0.7, 1.0), 0.15 * (-1) ** k); t += every * rng.uniform(0.9, 1.1); k += 1
def click(g=0.4):
    n = int(0.05 * SR); t = np.arange(n) / SR; y = bp(rng.normal(0, 1, n), 1500, 5000) * np.exp(-t * 120); return y / (np.abs(y).max() + 1e-9) * g
# wind bed (louder once it turns to horror)
wn = lp(rng.normal(0, 1, N), 380); lfo = 0.6 + 0.4 * np.sin(np.arange(N) / SR * 0.7) * np.sin(np.arange(N) / SR * 0.23 + 1)
hor = np.clip((np.arange(N) / SR - L(4) + 0.3) / 1.0, 0, 1) * (1 - ((np.arange(N) / SR > ST(11)) & (np.arange(N) / SR < ST(13)))); day = np.arange(N) / SR < L(4)
w = wn / np.abs(wn).max() * lfo * (0.05 + 0.07 * hor) * np.where(day, 0.6, 1.0); sfx[:, 0] += w; sfx[:, 1] += np.roll(w, 900)
# --- foley + SFX on the beats
CU = json.load(open('/home/claude/p16/build/cuts.json')); KN = CU['knocks']
def knock(g=0.6):
    n = int(0.35 * SR); t = np.arange(n) / SR; body = np.sin(2 * np.pi * 118 * t) * np.exp(-t * 22) + 0.6 * np.sin(2 * np.pi * 240 * t) * np.exp(-t * 35)
    y = body + lp(rng.normal(0, 1, n), 1800) * np.exp(-t * 80) * 0.8; return y / np.abs(y).max() * g
def clack(g=0.5):
    n = int(0.4 * SR); t = np.arange(n) / SR; y = bp(rng.normal(0, 1, n), 2000, 9000) * np.exp(-t * 90) + 0.35 * np.sin(2 * np.pi * 2350 * t) * np.exp(-t * 14) + 0.25 * np.sin(2 * np.pi * 3710 * t) * np.exp(-t * 18)
    return y / np.abs(y).max() * g
def rustle(dur=0.8, g=0.3):
    n = int(dur * SR); t = np.arange(n) / SR; am = np.abs(lp(rng.normal(0, 1, n), 25)); y = bp(rng.normal(0, 1, n), 1500, 8000) * am * np.sin(np.pi * t / dur)
    return y / (np.abs(y).max() + 1e-9) * g
def scratch(t0, t1, g=0.12):
    t = t0
    while t < t1: n = int(0.07 * SR); x = np.arange(n) / SR; y = bp(rng.normal(0, 1, n), 3000, 9000) * np.sin(np.pi * x / 0.07); put(y / np.abs(y).max(), t, g * rng.uniform(0.6, 1.0)); t += rng.uniform(0.06, 0.12)
def ticks(t0, t1, every=0.5, g=0.1):
    t = t0; k = 0
    while t < t1: put(click(1.0), t, g * (1.0 if k % 2 else 0.7)); t += every; k += 1
def creak(dur=1.6, g=0.3):
    n = int(dur * SR); t = np.arange(n) / SR; f = 70 + 25 * np.sin(t * 5.3) + 10 * rng.normal(0, 1, n).cumsum() / np.sqrt(n)
    y = ss.sawtooth(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.abs(np.sin(t * 17))); y = bp(y, 300, 2500) * np.sin(np.pi * t / dur); return y / np.abs(y).max() * g
def whoosh_(t, g=0.2): s('whoosh', t, g, dur=0.5)
put(clack(0.6), 0.38); put(rustle(1.0, 0.25), 0.6); s('heartbeat', 0.9, 0.2)
steps(1.9, L(2) + 2.0, 0.55, 0.12); whoosh_(ST(1) + 0.9, 0.18); put(knock(0.25), ST(1) + 1.6)
ticks(1.9, L(4) - 0.2, 0.36, 0.05); put(clack(0.45), ST(3) + 0.15); put(rustle(0.6, 0.3), ST(3) + 0.3); put(knock(0.2), ST(3) + 0.9)
scratch(L(3) + 0.9, LE(3), 0.06); put(rustle(0.7, 0.2), ST(4))
ticks(ST(6), L(5), 0.5, 0.12)
for kt in KN: put(knock(0.75), kt, 1.0, 0.1)
for kt in KN[:3]: put(clack(0.15), kt + 0.02)
s('heartbeat', L(6), 0.4); s('heartbeat', L(7), 0.35)
s('flicker', ST(9) + (ST(10) - ST(9)) * 0.62, 0.3, dur=1.0)
s('drone', L(8) - 0.2, 0.25, dur=2.5); steps(ST(10) + 0.3, ST(10) + 1.6, 0.7, 0.3)
steps(ST(11), ST(12) - 0.6, 0.6, 0.05); put(creak(1.6, 0.35), ST(12) - 1.1)
put(clack(0.6), L(10) - 0.15); put(rustle(1.2, 0.3), L(10) + 0.5); s('groan', L(10) - 0.2, 0.2, dur=1.6)
whoosh_(ST(14), 0.4); put(rustle(2.4, 0.45), ST(14) + 0.1); put(rustle(2.0, 0.35), ST(15) + 0.2); put(rustle(1.8, 0.3), ST(16))
s('heartbeat', L(13) + 0.4, 0.25); ticks(ST(17), ST(18), 0.5, 0.08)
scratch(L(14) + 0.35, L(14) + 1.6, 0.16)
put(knock(0.6), L(15) - 0.35); put(knock(0.6), L(15) - 0.1); put(creak(2.2, 0.4), L(15) + 0.5); s('wind', L(15) + 0.6, 0.25) if False else None
# --- mix
SC_, _ = sf.read('/home/claude/p16/build/score.wav'); SC_ = np.pad(SC_, ((0, max(0, N - len(SC_))), (0, 0)))[:N]
env = np.abs(voice); k = int(0.12 * SR); env = np.convolve(env, np.ones(k) / k, 'same'); duck = 1 - 0.55 * np.clip(env / 0.05, 0, 1)
mix = np.stack([voice, voice], 1) + sfx + SC_ * 0.42 * duck[:, None]; mix /= max(1.0, np.abs(mix).max() / 0.97)
sf.write('/home/claude/p16/build/mix.wav', mix.astype(np.float32), SR); print('mix ok', round(len(mix) / SR, 2))
