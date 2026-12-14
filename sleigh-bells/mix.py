# THE WRAPPER mix (stereo): voice + orchestral score + new foley (paper rips, snow crunch, wind, head clicks) + library SFX. -> build/mix.wav
import json, numpy as np, soundfile as sf, subprocess, scipy.signal as ss
SR = 44100; A = '/home/claude/ep22/audio/'; TM = json.load(open('/home/claude/p12/build/timing.json')); LN = TM['lines']; END = TM['end']
CU = json.load(open('/home/claude/p12/build/cuts.json')); FB = CU['fb']
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
def ST(i): return FB[i] / 24
N = int(END * SR) + SR; rng = np.random.default_rng(4)
voice, _ = sf.read('/home/claude/p12/build/voice.wav'); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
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
hor = np.clip((np.arange(N) / SR - L(6) + 0.3) / 1.0, 0, 1); day = (np.arange(N) / SR > ST(16))
w = wn / np.abs(wn).max() * lfo * (0.05 + 0.07 * hor) * np.where(day, 0.6, 1.0); sfx[:, 0] += w; sfx[:, 1] += np.roll(w, 900)
# --- foley + SFX on the beats
def jingle(t, n=8, g=0.35, spread=0.6):
    for k in range(n):
        tt = t + rng.uniform(0, spread); f0 = rng.uniform(2400, 4200); m = int(0.25 * SR); x = np.arange(m) / SR
        y = sum(np.sin(2 * np.pi * f0 * r * x) * w for r, w in ((1, 1), (2.7, 0.4), (5.1, 0.2))) * np.exp(-x * 18) * (1 + 0.5 * rng.normal(0, 1, m) * np.exp(-x * 60)); put(y / 2, tt, g * rng.uniform(0.5, 1), rng.uniform(-0.6, 0.6))
def crackle_bed(t0, t1, g=0.05):
    tt = t0
    while tt < t1: put(click(1.0), tt, g * rng.uniform(0.3, 1), -0.4); tt += rng.uniform(0.05, 0.4)
jingle(0.0, 14, 0.45, 1.2); s('crackle', 0.0, 0.12, dur=1.5); jingle(ST(1) + 0.2, 10, 0.25, 1.4)
crackle_bed(ST(2), ST(3)); jingle(L(3) - 0.2, 10, 0.35, 1.2); crackle_bed(ST(4), ST(5))
z = ST(4) + 0.45; put(crunch(), z + 0.45, 0.35)
for k in range(9): put(click(0.5), ST(5) + 0.2 + k * 0.033, 0.6, 0.2)
put(rip(0.45), ST(5) + 0.35, 0.6); s('whoosh', ST(5) + 0.35, 0.3)
s('sting67', L(5) + 0.05, 0.35); jingle(L(5), 6, 0.2, 0.5); s('heartbeat', ST(7), 0.35)
jingle(ST(8) + 0.2, 10, 0.25, 1.8); steps(ST(8), ST(9), 0.6, 0.15)
jingle(L(7) - 0.05, 18, 0.55, 0.5); s('flicker', L(7) + 0.1, 0.3, dur=0.8)
jingle(L(8) - 0.05, 20, 0.6, 0.5); s('thud', L(8) + 0.6, 0.45); s('thud', L(8) + 0.9, 0.45); s('thud', L(8) + 1.2, 0.5)
s('groan', ST(11), 0.35, dur=1.2); s('heartbeat', ST(11), 0.4); steps(ST(12), ST(12) + 0.7, 0.18, 0.25)
s('heartbeat', ST(13), 0.35); jingle(ST(13) + 0.5, 4, 0.08, 1.2)
s('freeze', L(12) + 0.4, 0.35); s('heartbeat', L(12), 0.45)
s('whoosh2', L(13) + 1.2, 0.4); s('boom', L(13) + 1.45, 0.45); jingle(L(13) + 1.4, 24, 0.6, 0.35)
s('static', ST(16) - 0.05, 0.1, dur=0.25); steps(ST(16), ST(17), 0.45, 0.12)
s('chime' if False else 'shine', ST(17) + 0.4, 0.15); jingle(ST(20) + 0.9, 5, 0.12, 0.8); s('crack', ST(20) + 1.05, 0.3)
# --- mix
SC_, _ = sf.read('/home/claude/p12/build/score.wav'); SC_ = np.pad(SC_, ((0, max(0, N - len(SC_))), (0, 0)))[:N]
env = np.abs(voice); k = int(0.12 * SR); env = np.convolve(env, np.ones(k) / k, 'same'); duck = 1 - 0.55 * np.clip(env / 0.05, 0, 1)
mix = np.stack([voice, voice], 1) + sfx + SC_ * 0.42 * duck[:, None]; mix /= max(1.0, np.abs(mix).max() / 0.97)
sf.write('/home/claude/p12/build/mix.wav', mix.astype(np.float32), SR); print('mix ok', round(len(mix) / SR, 2))
