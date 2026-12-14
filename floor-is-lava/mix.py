# THE FACE SHOP mix: voice + SFX on every beat + music bed (cuts out for the creepy parts). -> build/mix.wav
import json, numpy as np, soundfile as sf, subprocess
SR = 44100; A = '/home/claude/ep22/audio/'; d = json.load(open('build/timing.json')); LN = d['lines']; END = d['end']
def L(i): return LN[f'{i:02d}'][0]
voice, _ = sf.read('build/voice.wav'); N = int(END * SR) + SR; voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
def load(p, gain=1.0, ss=0.0):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(ss), '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64) * gain
sfx = np.zeros(N)
def put(name, t, g=0.5, arr=None):
    a = arr * g if arr is not None else load(A + name + '.wav', g); i = int(t * SR)
    if i >= N: return
    a = a[:N - i]; sfx[i:i + len(a)] += a
rng = np.random.default_rng(3)
def peel():
    n = int(0.42 * SR); t = np.arange(n) / SR; x = rng.normal(0, 1, n); y = np.zeros(n); f = np.linspace(4000, 900, n); ph = 0.0; out = np.zeros(n)
    import scipy.signal as ss
    b, a = ss.butter(2, [800 / (SR / 2), 6000 / (SR / 2)], 'band'); y = ss.lfilter(b, a, x) * (np.abs(np.sin(t * 2 * np.pi * 38)) ** 2 * 0.7 + 0.3)
    return y * np.minimum(1, t / 0.02) * np.exp(-t * 3.5) * 0.6
def clicks(dur=0.95, n=26):
    out = np.zeros(int(dur * SR) + 2000)
    for k in range(n):
        i = int(rng.uniform(0, dur) * SR); c = rng.normal(0, 1, 260) * np.exp(-np.arange(260) / 40) * rng.uniform(0.4, 1); out[i:i + 260] += c
    return out * 0.5
s = lambda name, t, g: put(name, t, g)
for i in range(2, 22): s('swoop', L(i) - 0.12, 0.12)
s('drone', 0.0, 0.2); s('tick', L(2) + 0.6, 0.3); s('steps', L(3), 0.45); s('crowd', L(3), 0.25); s('pop', L(4), 0.2)
s('boing', L(6) + 0.6, 0.2); s('tick', L(7) - 0.4, 0.4); s('bell', L(7) + 0.1, 0.6); s('rumble', L(8), 0.4); s('fire', L(8), 0.4); s('crackle', L(8) + 0.5, 0.35)
s('sizzle' if False else 'spray', L(9) + 0.9, 0.4); s('drop', L(10) + 0.3, 0.5); s('sting', L(10) + 0.35, 0.45); s('heartbeat', L(12), 0.4)
s('drone', L(13), 0.4); s('crack', L(14) + 0.3, 0.6); s('rumble', L(14), 0.5); s('groan', L(15) + 0.2, 0.5); s('sting67', L(15) + 1.2, 0.4)
s('heartbeat', L(17), 0.5); s('riser', L(18) - 0.2, 0.4); s('rumble', L(19), 0.6); s('boom', L(19) + 0.5, 0.5); s('roar', L(20) + 0.3, 0.35)
s('crack', L(21) + 0.6, 0.6); s('boom', L(21) + 0.7, 0.6); s('static', END - 1.3, 0.5)

# lava ambience bed: low rumble + random bubble pops + crackle, from noon to the end
import scipy.signal as _ss
n0 = int(L(8) * SR); n = N - n0; rr_ = np.random.default_rng(9); bed2 = rr_.normal(0, 1, n)
b_, a_ = _ss.butter(2, 120 / (SR / 2)); rum = _ss.lfilter(b_, a_, bed2) * 3.0
pops = np.zeros(n)
for k in range(int(n / SR * 6)):
    i = rr_.integers(0, n - 4000); f = rr_.uniform(120, 420); tt = np.arange(3000) / SR
    pops[i:i + 3000] += np.sin(2 * np.pi * f * tt * (1 + tt * 6)) * np.exp(-tt * 40) * rr_.uniform(0.2, 0.6)
amb = (rum + pops) * np.minimum(1, np.arange(n) / (1.2 * SR)) * 0.12
sfx[n0:] += amb[:N - n0]
# music: town part, cut at the whisper; back on RUN for the chase; cut again in the alley
m1 = load('/home/claude/piano/nightglow_square.mp3', 1.0); m2 = load('/home/claude/piano/nightglow_square.mp3', 1.0, 35.0); bed = np.zeros(N)
def seg_(m, t0, t1, fi=0.05, fo=0.5, g=0.26):
    i0, i1 = int(t0 * SR), int(t1 * SR); n = i1 - i0; a = np.resize(m, n).copy(); r = np.ones(n)
    r[:int(fi * SR)] = np.linspace(0, 1, int(fi * SR)); r[-int(fo * SR):] = np.linspace(1, 0, int(fo * SR)); bed[i0:i1] += a * r * g
seg_(m1, 0.0, L(7) - 0.05, 0.02, 0.3)
sc, _ = sf.read('build/score.wav'); i0 = int(L(7) * SR); m_ = min(len(sc), N - i0); bed[i0:i0 + m_] += sc[:m_] * 0.42
env = np.abs(voice); k = int(0.12 * SR); env = np.convolve(env, np.ones(k) / k, 'same'); duck = 1 - 0.55 * np.clip(env / 0.05, 0, 1)
mix = voice * 1.0 + sfx + bed * duck; mix /= max(1.0, np.abs(mix).max() / 0.97)
sf.write('build/mix.wav', mix.astype(np.float32), SR); print('mix ok', round(len(mix) / SR, 2))
