# FUNLAND mix: voice + SFX on every beat + the original score (carnival waltz -> tape-stop -> broken music box -> waltz again). -> build/mix.wav
import json, numpy as np, soundfile as sf, subprocess
SR = 44100; A = '/home/claude/ep22/audio/'; TM = json.load(open('/home/claude/p10/build/timing.json')); LN = TM['lines']; END = TM['end']
CU = json.load(open('/home/claude/p10/build/cuts.json')); FB = CU['fb']
def L(i): return LN[f'{i:02d}'][0]
def WT(w, n=0): return [x[1] for x in TM['words'] if w in x[0].lower()][n]
voice, _ = sf.read('/home/claude/p10/build/voice.wav'); N = int(END * SR) + SR; voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
def load(p, gain=1.0, ss=0.0):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(ss), '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64) * gain
sfx = np.zeros(N); bed = np.zeros(N)
def put(buf, a, t):
    i = int(t * SR)
    if i >= N or i < 0: return
    a = a[:N - i]; buf[i:i + len(a)] += a
def s(name, t, g=0.4, dur=None):
    a = load(A + name + '.wav', g)
    if dur: n = int(dur * SR); a = a[:n] * np.r_[np.ones(max(0, len(a[:n]) - 2205)), np.linspace(1, 0, min(2205, len(a[:n])))]
    put(sfx, a, t)
def tapestop(x, d=0.6):
    n = int(d * SR); n = min(n, len(x)); sp = np.linspace(1, 0, n) ** 1.6; idx = np.cumsum(sp); head = x[:len(x) - n]
    tail = np.interp(idx + len(head), np.arange(len(x)), x) * np.linspace(1, 0.2, n); return np.r_[head, tail]
def fade(x, fi=0.02, fo=0.05):
    x = x.copy(); a = int(fi * SR); b = int(fo * SR)
    if a: x[:a] *= np.linspace(0, 1, a)
    if b: x[-b:] *= np.linspace(1, 0, b)
    return x
W, _ = sf.read('/home/claude/p10/build/waltz.wav'); C, _ = sf.read('/home/claude/p10/build/creepy.wav'); t0c = L(15) - 0.2
# --- music arrangement
pos = 0.0                                                            # playhead inside the waltz
def waltz(t0, t1, stop=None, g=1.0, fi=0.02):
    global pos
    n = int((t1 - t0) * SR); x = W[int(pos * SR):int(pos * SR) + n]; pos += t1 - t0
    if stop: x = tapestop(x, stop)
    put(bed, fade(x, fi, 0.03) * g, t0)
waltz(0.0, L(2) + 0.35, stop=0.45)                                   # hook ... "Leaving is what costs you" -> tape-stop
waltz(L(3) - 0.05, L(11) + 0.75, stop=0.6)                           # Funland opened overnight ... the seat was empty -> stop
pos = 0.0; waltz(L(13) - 0.1, L(15) + 1.05, stop=1.0, g=0.9)         # teddy bear (still "fun") ... "Then the music changed." -> wind-down
cs = int((L(15) + 0.25 - t0c) * SR); put(bed, fade(C[cs:], 0.6, 0.05) * 1.1, L(15) + 0.25)   # broken music box + drone + braams
pos = 0.0; xw = W[:int((END - L(25) + 0.2) * SR)]; ix = np.arange(0, len(xw) - 1, 0.965); xw = np.interp(ix, np.arange(len(xw)), xw)  # the waltz again, slightly flat
put(bed, fade(tapestop(xw[:int((END - L(25) + 0.05) * SR)], 0.35), 0.05, 0.05) * 0.95, L(25) - 0.1)
# --- SFX
s('cheer', 0.0, 0.18); s('crowd', 0.0, 0.10); s('pop', 0.05, 0.3); s('ding', WT('free') - 0.05, 0.35)
s('sting67', L(2) + 0.35, 0.4); s('crowd', L(3), 0.10); s('steps', L(4), 0.35, 2.0); s('boing', L(4) + 0.25, 0.22); s('boing', L(4) + 1.3, 0.18)
s('shine', L(5) + 0.35, 0.3); s('drone', L(6) + 1.2, 0.18, 2.4); s('pop', L(7) + 0.2, 0.22)
s('beep', L(8) + 0.9, 0.25); s('beep', L(8) + 1.7, 0.25); s('cheer', L(8) + 2.0, 0.12)
s('static', L(9) - 0.15, 0.18, 0.5); s('boom', L(9) + 2.2, 0.16); s('pop', L(9) + 2.6, 0.2); s('boom', L(9) + 3.1, 0.14); s('sting', L(9) + 4.05, 0.35)
for k in range(7): s('tick', L(10) + 0.15 + k * 0.16, 0.16)
s('whoosh2', L(10) + 1.45, 0.45); s('cheer', L(10) + 1.6, 0.2); s('screech', L(10) + 1.7, 0.12, 1.0)
s('spin', L(11) + 0.3, 0.22); s('heartbeat', L(11) + 1.0, 0.3); s('win', L(13) + 0.45, 0.3); s('cheer', L(13) + 0.5, 0.14)
s('sting', L(14) + 0.95, 0.35); s('shine', L(14) + 1.2, 0.22); s('flicker', L(15) + 0.5, 0.45); s('drone', L(15) + 0.6, 0.2)
s('static', L(16) - 0.1, 0.28, 0.6); s('snap', L(16) + 2.45, 0.45); s('freeze', L(16) + 2.5, 0.25); s('groan', L(16) + 4.0, 0.25)
s('steps', L(17), 0.5, 1.35); s('heartbeat', L(17), 0.35); s('thud', L(17) + 1.6, 0.65); s('bonk', L(17) + 1.62, 0.18)
s('rumble', L(18), 0.4); s('groan', L(18) + 0.3, 0.3); s('riser', L(19), 0.35); s('flicker', L(19) + 0.2, 0.3); s('rumble', L(19) + 0.5, 0.3)
s('heartbeat', L(20), 0.4); s('redeye', L(21) + 0.25, 0.4); s('drone', L(22), 0.3); s('riser', L(22) + 1.4, 0.35)
s('chomp', L(23) + 0.15, 0.6); s('roar', L(23) + 0.2, 0.32); s('boom', L(23) + 0.2, 0.4)
s('rumble', L(24), 0.6); s('screech', L(24) + 0.3, 0.25, 1.5); s('crash', L(24) + 0.9, 0.2)
s('static', L(25) - 0.12, 0.22, 0.4); s('cheer', L(25) + 0.4, 0.16); s('static', END - 0.42, 0.45, 0.45)
for c in (2, 4, 5, 8, 14, 18, 24, 31, 35): s('swoop', FB[c] / 24 - 0.12, 0.2)          # whip-pan cuts
# --- mix: duck the music under the voice
env = np.abs(voice); k = int(0.12 * SR); env = np.convolve(env, np.ones(k) / k, 'same'); duck = 1 - 0.6 * np.clip(env / 0.05, 0, 1)
mix = voice * 1.0 + sfx + bed * 0.3 * duck; mix /= max(1.0, np.abs(mix).max() / 0.97)
sf.write('/home/claude/p10/build/mix.wav', mix.astype(np.float32), SR); print('mix ok', round(len(mix) / SR, 2))
