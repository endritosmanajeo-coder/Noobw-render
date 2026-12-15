# NEVER STOP SKATING mix (stereo): voice + orchestral score + new foley (paper rips, snow crunch, wind, head clicks) + library SFX. -> build/mix.wav
import json, numpy as np, soundfile as sf, subprocess, scipy.signal as ss
SR = 44100; A = '/home/claude/ep22/audio/'; TM = json.load(open('/home/claude/p14/build/timing.json')); LN = TM['lines']; END = TM['end']
CU = json.load(open('/home/claude/p14/build/cuts.json')); FB = CU['fb']
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
def ST(i): return FB[i] / 24
N = int(END * SR) + SR; rng = np.random.default_rng(4)
voice, _ = sf.read('/home/claude/p14/build/voice.wav'); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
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
hor = np.clip((np.arange(N) / SR - L(5) + 0.3) / 1.0, 0, 1); day = np.arange(N) / SR < 0
w = wn / np.abs(wn).max() * lfo * (0.05 + 0.07 * hor) * np.where(day, 0.6, 1.0); sfx[:, 0] += w; sfx[:, 1] += np.roll(w, 900)
# --- foley + SFX on the beats
def scrape(dur=0.5, g=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; y = bp(rng.normal(0, 1, n), 2500, 9000) * np.sin(np.pi * t / dur) ** 1.5; return y / (np.abs(y).max() + 1e-9) * g
def skating(t0, t1, every=0.5, g=0.1):
    t = t0; k = 0
    while t < t1: put(scrape(rng.uniform(0.35, 0.55)), t, g * rng.uniform(0.6, 1.0), 0.4 * (-1) ** k); t += every * rng.uniform(0.85, 1.15); k += 1
def icecrack(t, g=0.6):
    n = int(1.2 * SR); x = np.arange(n) / SR; hi = bp(rng.normal(0, 1, n), 1800, 9000) * np.exp(-x * 9) * (1 + 4 * (rng.random(n) < 0.01))
    lo = np.sin(2 * np.pi * 55 * x * (1 - 0.3 * x)) * np.exp(-x * 4); y = hi / (np.abs(hi).max() + 1e-9) + lo * 0.8; put(y / np.abs(y).max(), t, g)
def thump(g=0.5):
    n = int(0.25 * SR); x = np.arange(n) / SR; y = lp(rng.normal(0, 1, n), 300) * np.exp(-x * 25) + np.sin(2 * np.pi * 70 * x) * np.exp(-x * 18); return y / np.abs(y).max() * g
def banging(t0, t1, g=0.5):
    t = t0
    while t < t1: put(thump(), t, g * rng.uniform(0.7, 1.0)); t += 0.35 * rng.uniform(0.92, 1.08)
def snap(t, g=0.5):
    n = int(0.12 * SR); x = np.arange(n) / SR; y = bp(rng.normal(0, 1, n), 1200, 6000) * np.exp(-x * 60); put(y / np.abs(y).max(), t, g); s('whoosh', t + 0.02, 0.18, dur=0.4)
banging(0.0, 1.9, 0.55); icecrack(0.05, 0.5); s('whoosh', 0.9, 0.2, dur=0.6)
skating(1.9, L(5), 0.45, 0.08); s('whoosh', ST(5), 0.25, dur=0.6); skating(ST(5), ST(6), 0.3, 0.14)
snap(L(5) + 0.45); s('heartbeat', ST(7), 0.35); icecrack(L(6) + 0.3, 0.35); skating(L(6) + 0.4, L(7), 0.4, 0.06)
s('groan', L(7) - 0.1, 0.3, dur=1.4); skating(ST(10) + 0.8, ST(11), 0.4, 0.1)
banging(L(9) - 0.05, L(11) - 0.1, 0.65); icecrack(L(10), 0.45); s('heartbeat', L(10) + 0.4, 0.35)
skating(ST(13), ST(14), 0.28, 0.15); s('click', L(12) - 0.1, 0.3); s('click', L(12) + 0.5, 0.3)
skating(ST(15), END, 0.7, 0.1); s('drone', L(14), 0.35); s('heartbeat', L(14) + 0.5, 0.45); s('groan', L(14) + 1.6, 0.45, dur=1.8); icecrack(L(15) - 0.05, 0.5)
# --- mix
SC_, _ = sf.read('/home/claude/p14/build/score.wav'); SC_ = np.pad(SC_, ((0, max(0, N - len(SC_))), (0, 0)))[:N]
env = np.abs(voice); k = int(0.12 * SR); env = np.convolve(env, np.ones(k) / k, 'same'); duck = 1 - 0.55 * np.clip(env / 0.05, 0, 1)
mix = np.stack([voice, voice], 1) + sfx + SC_ * 0.42 * duck[:, None]; mix /= max(1.0, np.abs(mix).max() / 0.97)
sf.write('/home/claude/p14/build/mix.wav', mix.astype(np.float32), SR); print('mix ok', round(len(mix) / SR, 2))
