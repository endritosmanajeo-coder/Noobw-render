"""Ep9 sound, kit rules: the voice is king, a quiet bed under it (never stopping), narrated sound words + a few real hits."""
import numpy as np, soundfile as sf, os, subprocess
import scipy.signal as ss
SR = 44100; HERE = os.path.dirname(os.path.abspath(__file__)); END = 50.0; N = int(END*SR)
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
_r = np.random.default_rng(3).standard_normal(int(4*SR)).astype(np.float32)
_b, _a = ss.butter(2, [600/(SR/2), 7000/(SR/2)], "band"); rain = ss.lfilter(_b, _a, _r).astype(np.float32)
_d = np.zeros_like(rain); _ix = np.random.default_rng(4).integers(0, len(rain), 900); _d[_ix] = np.random.default_rng(5).uniform(0.3, 1.0, 900)
rain = (rain*0.5 + ss.lfilter(*ss.butter(2, 2500/(SR/2), "high"), np.convolve(_d, np.exp(-np.arange(200)/30), "same"))*0.6).astype(np.float32); rain /= np.abs(rain).max()
def rainbed(t0, t1, g):
    if rain is None: return
    seg = np.tile(rain, int((t1-t0)*SR/len(rain))+2)[:int((t1-t0)*SR)].copy(); f = int(0.3*SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f); put(fx, seg, t0, g)
for a_, b_ in ((0.5, 7.45), (12.1, 18.1), (27.8, 42.74)): rainbed(a_, b_, 0.22)
put(fx, sfx("whoosh2"), 1.6, 0.35)
put(fx, sfx("swoop"), 3.0, 0.3)
put(fx, sfx("pop"), 20.62, 0.5); put(fx, sfx("click"), 21.15, 0.6); put(fx, sfx("click"), 21.25, 0.5); put(fx, sfx("pop"), 21.76, 0.5); put(fx, sfx("boom"), 22.5, 0.3)
put(fx, sfx("rumble")[:int(1.8*SR)], 28.0, 0.5)
put(fx, sfx("boom"), 34.7, 0.45)
put(fx, sfx("whoosh"), 38.2, 0.3); put(fx, sfx("whoosh"), 39.4, 0.3)
put(fx, sfx("shine"), 42.8, 0.3)
# the bed sits 12-15 dB under the voice and ducks a little more while he talks
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-0.4*np.clip(env/0.03, 0, 1)
bedlvl = 0.4
mix = np.tanh(voice*1.25+fx*0.8+bed*bedlvl*duck)*0.93
fo = int(0.4*SR); mix[-fo:] *= np.linspace(1, 0, fo)
TAG = os.environ.get("TAG", ""); sf.write(f"soundtrack{TAG}.wav", np.stack([mix, mix], 1), SR)
os.system(f"ffmpeg -y -loglevel error -i soundtrack{TAG}.wav -af loudnorm=I=-14:TP=-1.5 -ar 44100 -c:a aac -b:a 192k soundtrack{TAG}.m4a")
print("ok", N/SR)
