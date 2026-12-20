# THE WHISTLE mix (stereo): voice + score + new foley (door knocks, mail-slot clacks, paper, pen, clock, wind) + library SFX. -> build/mix.wav
import json, numpy as np, soundfile as sf, subprocess, scipy.signal as ss
SR = 44100; A = '/home/claude/assets/audio/'; TM = json.load(open('/home/claude/p17/build/timing.json')); LN = TM['lines']; END = TM['end']
CU = json.load(open('/home/claude/p17/build/cuts.json')); FB = CU['fb']
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
def ST(i): return FB[i] / 24
N = int(END * SR) + SR; rng = np.random.default_rng(4)
voice, _ = sf.read('/home/claude/p17/build/voice.wav'); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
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
hor = np.ones(N); day = np.arange(N) / SR < 0
w = wn / np.abs(wn).max() * lfo * (0.05 + 0.07 * hor) * np.where(day, 0.6, 1.0); sfx[:, 0] += w; sfx[:, 1] += np.roll(w, 900)
# --- foley: water lapping under the stilts, creaking wood, fog wind, heartbeat, whooshes
def creak(dur=1.6, g=0.3):
    n = int(dur * SR); t = np.arange(n) / SR; f = 70 + 25 * np.sin(t * 5.3)
    y = ss.sawtooth(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.abs(np.sin(t * 17))); y = bp(y, 300, 2500) * np.sin(np.pi * t / dur); return y / np.abs(y).max() * g
lap = bp(rng.normal(0, 1, N), 150, 900); env_ = np.clip(np.sin(2 * np.pi * 0.31 * np.arange(N) / SR) + 0.3 * np.sin(2 * np.pi * 0.83 * np.arange(N) / SR), 0, None) ** 2
lap = lap / np.abs(lap).max() * env_ * 0.06; sfx[:, 0] += lap; sfx[:, 1] += np.roll(lap, 2000)
for tc in (1.0, L(3) + 0.8, L(6) + 0.3, L(8) - 0.3): put(creak(1.5, 0.22), tc)
CU = json.load(open('/home/claude/p17/build/cuts.json')); FBs = CU['fb']
for fb in FBs[1:-1]: s('whoosh', fb / 24 - 0.12, 0.12, dur=0.4)
s('heartbeat', L(6), 0.3); s('heartbeat', L(7), 0.45); s('drone', L(7) - 0.3, 0.3, dur=3.5); s('groan', L(5) + 1.5, 0.2, dur=2.0)
# --- mix
SC_, _ = sf.read('/home/claude/p17/build/score.wav'); SC_ = np.pad(SC_, ((0, max(0, N - len(SC_))), (0, 0)))[:N]
env = np.abs(voice); k = int(0.12 * SR); env = np.convolve(env, np.ones(k) / k, 'same'); duck = 1 - 0.55 * np.clip(env / 0.05, 0, 1)
mix = np.stack([voice, voice], 1) + sfx + SC_ * 0.42 * duck[:, None]; mix /= max(1.0, np.abs(mix).max() / 0.97)
sf.write('/home/claude/p17/build/mix.wav', mix.astype(np.float32), SR); print('mix ok', round(len(mix) / SR, 2))
