"""Assemble the Steal-an-Egg Short soundtrack and write timeline.json for the animation."""
import numpy as np, soundfile as sf, json
from scipy.signal import resample_poly
SR = 44100
def load(p, vol=1.0):
    x, sr = sf.read(p, dtype="float32")
    if x.ndim > 1: x = x.mean(1)
    if sr != SR: x = resample_poly(x, SR, sr).astype(np.float32)
    return x*vol
def trim(x, th=0.02):
    idx = np.where(np.abs(x) > th*np.abs(x).max())[0]; a = max(0, idx[0]-int(.03*SR)); b = min(len(x), idx[-1]+int(.08*SR)); return x[a:b]
V = {i: trim(load(f"lines/{i:02d}.wav")) for i in range(1, 12)}
dur = {i: len(v)/SR for i, v in V.items()}
# --- timeline (seconds). gap = comedic beat before the line ---
plan = [(1, .5), (2, .35), (3, .25), (4, .9), (5, .55), (6, .15), (7, .1), (8, 1.2), (9, 1.3), (10, .6), (11, .2)]
T = {}; t = 0
for i, gap in plan: t += gap; T[i] = round(t, 2); t += dur[i]
END = t + 2.6
N = int(END*SR); voice = np.zeros(N); sfx = np.zeros(N); mus = np.zeros(N)
def put(buf, x, at, vol=1.0):
    i = int(at*SR); j = min(N, i+len(x)); buf[i:j] += x[:j-i]*vol
for i in V: put(voice, V[i], T[i], 1.0)
S = lambda k: load(f"audio/sfx_{k}.wav")
ev = {  # sound events, also used as animation cues
    "egg_glow": T[1]-.3, "chicken_bloop": T[2]+1.9, "lockin_whoosh": T[3]+.2,
    "trap_place": T[4]+1.0, "trap_snap": T[5]-.35, "grab_pop": T[6]+.25, "grab_coin": T[6]+.5,
    "chase_whoosh": T[5]-.35+7.1, "bat_bonk": T[5]-.35+8.2, "safe_ding": T[8]-.5, "riser": T[9]-1.4,
    "egg_crack": T[9]-.2, "rainbow_sparkle": T[9]+.9, "pro_thud": T[10]-.25, "win": T[11]+dur[11]+.05,
}
for k, at, vol in [("sparkle", ev["egg_glow"], .5), ("bloop", ev["chicken_bloop"], .6), ("whoosh", ev["lockin_whoosh"], .7),
                   ("click", ev["trap_place"], .8), ("snap", ev["trap_snap"], .9), ("pop", ev["grab_pop"], .7), ("coin", ev["grab_coin"], .5),
                   ("whoosh", ev["chase_whoosh"], .6), ("bonk", ev["bat_bonk"], .8), ("ding", ev["safe_ding"], .6), ("riser", ev["riser"], .5),
                   ("crack", ev["egg_crack"], .9), ("sparkle", ev["rainbow_sparkle"], .8), ("thud", ev["pro_thud"], .6), ("win", ev["win"], .7)]:
    put(sfx, S(k), at, vol)
# music: main hook at start (low), sneak during trap plan, main loud for chase -> end
main = load("audio/music_main.wav"); sneak = load("audio/music_sneak.wav")
def seg(x, a, b, off, vol, fin=.15, fout=.3):
    y = x[int(off*SR):int(off*SR)+int((b-a)*SR)].copy(); n = len(y)
    y[:int(fin*SR)] *= np.linspace(0, 1, int(fin*SR)); y[n-int(fout*SR):] *= np.linspace(1, 0, int(fout*SR)); put(mus, y, a, vol)
seg(main, 0, T[3], 0, .35)
seg(sneak, T[3]+.2, ev["trap_snap"], 0, .45)
seg(main, ev["trap_snap"]+.1, ev["riser"], 7.5, .45)
seg(main, T[9]+.6, END, 0, .45, fout=1.0)
# duck music under voice
envv = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-0.55*np.clip(envv/0.05, 0, 1)
mix = voice*1.0 + sfx*.8 + mus*duck
mix = np.tanh(mix*1.1)*.9
sf.write("soundtrack.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
json.dump({"lines": T, "dur": {k: round(v, 2) for k, v in dur.items()}, "ev": {k: round(v, 2) for k, v in ev.items()}, "end": round(END, 2)}, open("timeline.json", "w"), indent=1)
print(round(END, 2), T)
