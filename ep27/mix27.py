"""Ep11 sound, kit rules: the voice is king, a quiet bed under it (never stopping), narrated sound words + a few real hits."""
import numpy as np, soundfile as sf, os, subprocess
import scipy.signal as ss
SR = 44100; HERE = os.path.dirname(os.path.abspath(__file__)); END = 52.0; N = int(END*SR)
def load(p):
    if p.endswith(".mp3"): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-ar", str(SR), "-ac", "1", "/tmp/_l.wav"]); p = "/tmp/_l.wav"
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: x = ss.resample_poly(x, SR, sr).astype(np.float32)
    return x
def put(buf, x, t, g=1.0):
    i = int(t*SR); n = min(len(x), len(buf)-i)
    if n > 0: buf[i:i+n] += x[:n]*g
voice = np.zeros(N, np.float32); fx = np.zeros(N, np.float32); bed = np.zeros(N, np.float32)
put(voice, load("voice.wav"), 0.0)
# the bed: the kit's own bed, looped with crossfades so it never stops; darker (low-pass) at night
b = load(os.environ.get("BED", os.path.join(HERE, "music", "intown.mp3")))
xf = int(1.5*SR); fade = np.linspace(0, 1, xf, dtype=np.float32); pos = 0
while pos < N:
    seg = b.copy(); seg[:xf] *= fade; seg[-xf:] *= fade[::-1]; put(bed, seg, pos/SR); pos += len(b)-xf
def knock(strength=1.0, seed=1):
    n = int(0.22*SR); tt = np.arange(n)/SR; rng = np.random.default_rng(seed)
    body = np.sin(2*np.pi*95*tt)*np.exp(-tt*28)+0.6*np.sin(2*np.pi*190*tt)*np.exp(-tt*40)+0.35*np.sin(2*np.pi*410*tt)*np.exp(-tt*60)
    click = rng.standard_normal(n)*np.exp(-tt*300)*0.5
    return (np.tanh((body+click)*2.2)*0.8*strength).astype(np.float32)
A = os.path.join(HERE, "audio"); sfx = lambda n: load(os.path.join(A, n+".wav"))
put(fx, sfx("crickets")[:int(17*SR)], 0.0, 0.18); put(fx, sfx("crickets")[:int(17*SR)], 26.9, 0.18)   # the night field
put(fx, sfx("redeye"), 2.1, 0.35); put(fx, sfx("sting"), 2.2, 0.35)       # the eyes light up
put(fx, sfx("drone")[:int(3.0*SR)], 3.0, 0.22)
put(fx, sfx("boom"), 5.84, 0.35)                                       # Forever.
put(fx, sfx("scratch"), 21.15, 0.55); put(fx, sfx("stop"), 21.2, 0.4)   # the music stopped
put(fx, sfx("crowd")[:int(1.2*SR)], 21.7, 0.35)
put(fx, sfx("splash"), 20.45, 0.35); put(fx, sfx("thud"), 20.5, 0.4)   # cake
put(fx, sfx("redeye"), 28.1, 0.4); put(fx, sfx("sting"), 28.15, 0.5)   # eyes open
put(fx, sfx("heartbeat")[:int(4.0*SR)], 29.0, 0.4)
put(fx, sfx("swoop"), 30.2, 0.3); put(fx, sfx("flap"), 31.4, 0.3)
put(fx, sfx("spin"), 38.1, 0.4); put(fx, sfx("spin"), 39.2, 0.5)
put(fx, sfx("bonk"), 40.5, 0.4); put(fx, sfx("thud"), 41.25, 0.6)
put(fx, sfx("thud"), 42.3, 0.5)
put(fx, sfx("crash"), 43.39, 0.7); put(fx, sfx("boom"), 43.4, 0.6); put(fx, sfx("flap"), 43.5, 0.45); put(fx, sfx("flap"), 43.8, 0.35)
put(fx, sfx("win"), 44.6, 0.3)                                         # dawn
put(fx, sfx("boing"), 48.1, 0.35)
put(fx, sfx("crackle")[:int(1.5*SR)], 49.6, 0.3); put(fx, sfx("sting"), 50.0, 0.4)   # the hand twitches
# the bed sits 12-15 dB under the voice and ducks a little more while he talks
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-0.4*np.clip(env/0.03, 0, 1)
bedlvl = 0.4
mix = np.tanh(voice*1.25+fx*0.8+bed*bedlvl*duck)*0.93
fo = int(0.4*SR); mix[-fo:] *= np.linspace(1, 0, fo)
TAG = os.environ.get("TAG", ""); sf.write(f"soundtrack{TAG}.wav", np.stack([mix, mix], 1), SR)
os.system(f"ffmpeg -y -loglevel error -i soundtrack{TAG}.wav -af loudnorm=I=-14:TP=-1.5 -ar 44100 -c:a aac -b:a 192k soundtrack{TAG}.m4a")
print("ok", N/SR)
