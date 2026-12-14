# THE WRAPPER mix (stereo): voice + orchestral score + new foley (paper rips, snow crunch, wind, head clicks) + library SFX. -> build/mix.wav
import json, numpy as np, soundfile as sf, subprocess, scipy.signal as ss
SR = 44100; A = '/home/claude/ep22/audio/'; TM = json.load(open('/home/claude/p11/build/timing.json')); LN = TM['lines']; END = TM['end']
CU = json.load(open('/home/claude/p11/build/cuts.json')); FB = CU['fb']
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
def ST(i): return FB[i] / 24
N = int(END * SR) + SR; rng = np.random.default_rng(4)
voice, _ = sf.read('/home/claude/p11/build/voice.wav'); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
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
hor = np.clip((np.arange(N) / SR - L(18) + 0.3) / 1.0, 0, 1); day = ((np.arange(N) / SR > ST(20)) & (np.arange(N) / SR < ST(22))) | (np.arange(N) / SR > ST(33))
w = wn / np.abs(wn).max() * lfo * (0.05 + 0.07 * hor) * np.where(day, 0.6, 1.0); sfx[:, 0] += w; sfx[:, 1] += np.roll(w, 900)
# --- foley + SFX on the beats
s('whoosh2', 0.0, 0.45); put(rip(0.3), 0.02, 0.5); s('roar', 0.05, 0.22, dur=0.6)
put(rip(), ST(2) + 0.25, 0.45, 0.3); s('pop', ST(2) + 0.25, 0.2); put(click(), 3.05, 0.6, -0.5); s('flicker', 3.07, 0.25, -0.5, 0.4)
for k in range(3): put(rip(0.3), ST(3) + 0.85 + k * 0.9, 0.4, 0.2 * (-1) ** k)
for k in range(8): s('pop', ST(4) + 0.08 + k * 0.17, 0.12, 0.3 * (-1) ** k)
s('whoosh', ST(6) - 0.1, 0.18); put(crunch(), ST(6) + 2.1 + 0.5, 0.4)
for k in range(3): put(rip(0.28), ST(7) + 0.75 + k * 0.8, 0.45, 0.3)
for k in range(3): put(rip(0.28), ST(8) + 0.5 + k * 0.5, 0.3, 0.3)
put(click(), L(6) + 1.95, 0.7, 0.4); s('flicker', L(6) + 1.97, 0.3, 0.4, 0.5)
for k in range(6): put(click(), L(7) + 0.35 + k * 0.42, 0.55, 0.6 * (-1) ** k); put(rip(0.25), L(7) + 0.3 + k * 0.42, 0.3, 0.2)
steps(ST(11), ST(11) + 0.9, 0.33, 0.2)
put(crunch(), ST(15) + 0.55 + 0.45, 0.45); s('pop', ST(16) + 0.32, 0.3); put(rip(0.5), ST(16) + 0.35, 0.55)
s('whoosh', L(14) - 0.05, 0.4); s('whoosh2', L(14) + 0.2, 0.35); put(rip(0.6), L(14) + 0.1, 0.5); s('thud', L(14) - 0.1 + 0.9, 0.55); put(rip(0.25), L(14) + 0.8, 0.5)
steps(ST(19), ST(19) + 0.8, 0.2, 0.25)
s('flicker', ST(22), 0.4, dur=1.2); s('drone', ST(22), 0.25)
s('groan', ST(23) + 0.05, 0.4); s('rumble', ST(23), 0.35); put(rip(0.9), ST(23) + 0.1, 0.35)
tt = ST(25)
while tt < ST(26) - 0.1: put(click(), tt + 0.1, 0.5, 0.3); tt += 0.45
put(rip(1.2), L(21) + 0.2, 0.45); put(rip(0.4), L(21) + 1.0, 0.5); s('heartbeat', L(21), 0.35)
put(click(), ST(27) + 0.17, 0.9); s('crack', ST(27) + 0.17, 0.4); s('sting67', ST(27) + 0.2, 0.3)
steps(ST(28), ST(29), 0.14, 0.3); s('heartbeat', ST(28), 0.4)
for k in range(10): put(click(0.3), ST(28) + 0.05 + k * 0.11, 0.6, 0.2)
s('heartbeat', ST(29), 0.35); steps(ST(29), ST(29) + 0.8, 0.22, 0.25)
s('groan', ST(31) + 0.25, 0.4, dur=1.4); s('riser', ST(31), 0.3); put(rip(0.8), ST(31) + 0.8, 0.4)
s('static', L(26) - 0.15, 0.15, dur=0.3)
# --- mix
SC_, _ = sf.read('/home/claude/p11/build/score.wav'); SC_ = np.pad(SC_, ((0, max(0, N - len(SC_))), (0, 0)))[:N]
env = np.abs(voice); k = int(0.12 * SR); env = np.convolve(env, np.ones(k) / k, 'same'); duck = 1 - 0.55 * np.clip(env / 0.05, 0, 1)
mix = np.stack([voice, voice], 1) + sfx + SC_ * 0.42 * duck[:, None]; mix /= max(1.0, np.abs(mix).max() / 0.97)
sf.write('/home/claude/p11/build/mix.wav', mix.astype(np.float32), SR); print('mix ok', round(len(mix) / SR, 2))
