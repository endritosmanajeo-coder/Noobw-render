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
# HOOK
for k, tt in enumerate((0.42, 0.62, 0.82, 1.02, 1.22)): s('pop', tt, 0.32)
s('swoop', 1.72, 0.25); s('drone', 3.6, 0.3); s('tick', 5.15, 0.35); s('tick', 6.3, 0.3); s('swoop', 7.25, 0.15)
s('swoop', L(4) + 3.55, 0.2); s('thud', L(4) + 4.2, 0.25); s('steps', L(5), 0.25); s('pop', L(6) + 0.3, 0.2); s('boing', L(6) + 0.6, 0.2)
s('skid', L(7) - 0.1, 0.45); s('whoosh', L(7) - 0.15, 0.3); s('shine', L(7) + 0.7, 0.35); s('swoop', L(7) + 1.9, 0.18)
s('riser', L(8) - 0.2, 0.25); s('drone', L(8), 0.3); s('groan', L(9) + 0.05, 0.45); s('thud', L(9) + 0.55, 0.4); s('rumble', L(10) - 0.1, 0.3)
put('', L(10) + 1.75, 0.9, peel()); s('sting', L(10) + 1.8, 0.25); s('pop', L(11) + 0.15, 0.55); s('star', L(11) + 0.2, 0.4); s('cheer', L(11) + 0.4, 0.22)
s('whoosh', L(12) + 0.1, 0.4); s('drop', L(12) + 1.05, 0.35); s('click', L(12) + 1.1, 0.3)
s('heartbeat', L(14) - 0.2, 0.4); s('sting', L(14) + 0.75, 0.3); s('steps', L(15) - 0.1, 0.28); s('heartbeat', L(15) + 0.4, 0.35)
s('groan', L(16) + 1.1, 0.5); s('drone', L(17) - 0.2, 0.45); s('rumble', L(17), 0.3); s('choir', L(17) + 0.3, 0.16); s('heartbeat', L(18), 0.45)
put('', L(19) + 0.05, 0.9, clicks()); s('riser', L(19) - 0.3, 0.4); s('groan', L(19) + 1.35, 0.55); s('crack', L(19) + 1.6, 0.35)
s('sting', L(20) - 0.05, 0.6); s('boom', L(20) - 0.02, 0.5); s('steps', L(20) + 0.6, 0.45)
s('rumble', L(21) - 0.1, 0.55); s('crash', L(21) + 0.75, 0.6); s('boom', L(21) + 0.9, 0.6); s('thud', L(21) + 1.9, 0.5); s('crash', L(21) + 2.0, 0.3)
s('cheer', L(22) - 0.1, 0.35); s('crowd', L(22), 0.3)
for tt in np.arange(51.3, 55.0, 1.31): s('thud', tt, 0.45)
s('steps', L(23) - 0.1, 0.4); s('cheer', L(23), 0.2); s('boom', L(23) + 1.6, 0.75); s('crash', L(23) + 1.62, 0.3)
s('skid', L(24) + 0.45, 0.3); s('heartbeat', L(24) + 0.8, 0.5); s('drone', L(24) + 1.3, 0.45); s('groan', L(24) + 1.5, 0.3)
s('whoosh2', L(25) - 0.1, 0.35); s('rumble', L(25), 0.25); s('choir', L(26) + 0.1, 0.22); s('shine', L(26) + 0.2, 0.2)
s('slowmo', L(27) - 0.15, 0.3); s('shine', L(27) - 0.1, 0.3); s('sting', L(27) + 2.4, 0.35); s('heartbeat', L(28), 0.45); s('drone', L(29) - 0.2, 0.4); s('riser', L(30) - 2.0, 0.3)
s('static', L(30) + 1.62, 0.6); s('sting67', L(30) + 1.65, 0.55)
# music: town part, cut at the whisper; back on RUN for the chase; cut again in the alley
m1 = load('/home/claude/piano/nightglow_square.mp3', 1.0); m2 = load('/home/claude/piano/nightglow_square.mp3', 1.0, 35.0); bed = np.zeros(N)
def seg_(m, t0, t1, fi=0.05, fo=0.5, g=0.26):
    i0, i1 = int(t0 * SR), int(t1 * SR); n = i1 - i0; a = np.resize(m, n).copy(); r = np.ones(n)
    r[:int(fi * SR)] = np.linspace(0, 1, int(fi * SR)); r[-int(fo * SR):] = np.linspace(1, 0, int(fo * SR)); bed[i0:i1] += a * r * g
seg_(m1, 0.0, L(13) - 0.2, 0.02, 0.6); seg_(m2, L(20) - 0.05, L(24) + 0.6, 0.02, 0.9, 0.3)
env = np.abs(voice); k = int(0.12 * SR); env = np.convolve(env, np.ones(k) / k, 'same'); duck = 1 - 0.55 * np.clip(env / 0.05, 0, 1)
mix = voice * 1.0 + sfx + bed * duck; mix /= max(1.0, np.abs(mix).max() / 0.97)
sf.write('build/mix.wav', mix.astype(np.float32), SR); print('mix ok', round(len(mix) / SR, 2))
