"""Ep6 the 3 AM knock: voice timeline, events, synthesized knocks, sfx, music mix, lip-sync amplitudes."""
import numpy as np, soundfile as sf, json, os, subprocess
SR = 44100; HERE = os.path.dirname(os.path.abspath(__file__))
def load(p):
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: import scipy.signal as ss; x = ss.resample_poly(x, SR, sr).astype(np.float32)
    return x
def trim(x, th=0.015): i = np.where(np.abs(x) > th)[0]; return x[max(0, i[0]-300):i[-1]+2000] if len(i) else x
V = {k: trim(load(f"emo/{k:02d}.wav")) for k in range(13)}
D = {k: len(v)/SR for k, v in V.items()}
T, E = {}, {}
T[0] = 0.6; T[1] = T[0]+D[0]+0.5
E["tuck"] = T[1]+D[1]+0.4; T[2] = E["tuck"]+0.5; E["sleep"] = T[2]+D[2]+0.7
E["knock"] = E["sleep"]+1.9
T[3] = E["knock"]+2.7; T[4] = T[3]+D[3]+0.6; T[5] = T[4]+D[4]+0.5
E["peep"] = T[5]+D[5]+0.4; T[6] = E["peep"]+1.9; E["turn"] = T[6]+D[6]+0.5
T[7] = E["turn"]+0.9; T[8] = T[7]+D[7]+0.8; T[9] = T[8]+D[8]+0.9
E["open"] = T[9]+D[9]+0.3; E["hug"] = E["open"]+1.6; E["reveal"] = E["hug"]+1.7
T[10] = E["reveal"]+0.4; T[11] = T[10]+D[10]+1.0
T[12] = T[11]+D[11]+0.35; E["endcard"] = T[12]+D[12]+0.6; E["end"] = E["endcard"]+3.2
T = {k: round(v, 2) for k, v in T.items()}; E = {k: round(v, 2) for k, v in E.items()}
ks = sorted(T)
for a_, b_ in zip(ks, ks[1:]): assert T[a_]+D[a_] < T[b_]-0.2, f"voice overlap {a_}->{b_}"
json.dump(E, open("music_cues.json", "w"))
END = E["end"]; N = int(END*SR); voice = np.zeros(N, np.float32); fx = np.zeros(N, np.float32)
def put(buf, x, t, g=1.0):
    i = int(t*SR); n = min(len(x), len(buf)-i)
    if n > 0: buf[i:i+n] += x[:n]*g
# the twin speaks through a door: muffle his lines (low-pass) — except "Don't trust anyone inside!" which bleeds through louder
import scipy.signal as ss
lp = ss.butter(4, 1800/(SR/2), "low", output="sos")
for k in ks:
    x = V[k]
    if k in (3, 5, 8): x = ss.sosfilt(lp, x).astype(np.float32)*1.3
    put(voice, x, T[k], 1.0)
# synthesized wooden knocks
def knock(strength=1.0):
    n = int(0.22*SR); tt = np.arange(n)/SR; rng = np.random.default_rng(int(strength*100))
    body = np.sin(2*np.pi*95*tt)*np.exp(-tt*28)+0.6*np.sin(2*np.pi*190*tt)*np.exp(-tt*40)+0.35*np.sin(2*np.pi*410*tt)*np.exp(-tt*60)
    click = rng.standard_normal(n)*np.exp(-tt*300)*0.5
    return (np.tanh((body+click)*2.2)*0.8*strength).astype(np.float32)
for k in range(3): put(fx, knock(1.0), E["knock"]+k*0.55, 1.0)
for k in range(3): put(fx, knock(0.6), E["knock"]+2.3+k*0.4, 0.7)
for k in range(3): put(fx, knock(0.8), E["endcard"]+0.3+k*0.55, 0.9)   # it's knocking on YOUR door now
A = os.path.join(HERE, "audio"); sfx = lambda n: load(os.path.join(A, n+".wav"))
cr = sfx("crickets"); put(fx, cr[:int(min(len(cr)/SR, E["tuck"]+0.5)*SR)], 0.0, 0.25)
put(fx, sfx("heartbeat")[:int((E["open"]-T[4])*SR)], T[4], 0.3)
put(fx, sfx("sting"), E["turn"]+0.05, 0.5); put(fx, sfx("whoosh"), E["turn"]-0.05, 0.3)
put(fx, sfx("whoosh2"), E["open"], 0.35); put(fx, sfx("drone")[:int(4*SR)], E["reveal"]-0.2, 0.25); put(fx, sfx("sting"), E["reveal"]+1.0, 0.35)
subprocess.run("python3 creepy_theme.py", shell=True)
mus = load("music/creepy_theme.wav"); mb = np.zeros(N, np.float32); put(mb, mus[:N], 0.0)
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-0.5*np.clip(env/0.03, 0, 1)
mix = np.tanh(voice*1.35+fx*0.8+mb*0.85*duck)*0.92
sf.write("voice_only.wav", voice, SR); sf.write("soundtrack.wav", np.stack([mix, mix], 1), SR)
os.system("ffmpeg -y -loglevel error -i soundtrack.wav -af loudnorm=I=-14:TP=-1.5 -ar 44100 -c:a aac -b:a 192k soundtrack.m4a")
SPK = {2: "mom", 6: "mom", 7: "mom", 4: "kid", 9: "kid", 11: "kid", 12: "kid", 3: "twin", 5: "twin", 8: "twin"}; FPS = 30
amp = {w: np.zeros(int(END*FPS)+10) for w in ("kid", "mom", "twin")}
for k, w in SPK.items():
    x = V[k]; hop = SR//FPS
    for f in range(int(D[k]*FPS)):
        s = x[f*hop:(f+1)*hop]; fr = int(T[k]*FPS)+f
        if len(s) and fr < len(amp[w]): amp[w][fr] = max(amp[w][fr], float(np.sqrt((s**2).mean())))
for w in amp:
    nz = amp[w][amp[w] > 0]; amp[w] = np.clip(amp[w]/(np.percentile(nz, 90)+1e-6), 0, 1.2) if len(nz) else amp[w]
json.dump({w: [round(float(v), 3) for v in a] for w, a in amp.items()}, open("amp.json", "w"))
json.dump({"lines": T, "dur": {k: round(v, 3) for k, v in D.items()}, "ev": E, "end": END}, open("timeline.json", "w"), indent=1)
print("ok END", END, {k: (T[k], round(T[k]+D[k], 2)) for k in ks}, E)
